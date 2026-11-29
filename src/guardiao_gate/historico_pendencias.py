"""Persistência local do simulador PEN; transações não dependem de um processo só."""
from __future__ import annotations

from contextlib import contextmanager
import copy
import hashlib
import json
from pathlib import Path
import sqlite3

from .pendencias import utc

STORE_VERSION = 'PEND-STORE-0.1'


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def fingerprint(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


class StoreUnavailable(RuntimeError):
    pass


class PendingStore:
    """Somente executor confiável. Não oferecer esta API ao agente.

    A fronteira é a API de ferramentas, não isolamento contra código Python ou
    contra um usuário que consiga alterar o banco e os arquivos do projeto.
    """
    def __init__(self, path, snapshot):
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.audit_available = True
        self.reserve_available = True
        with self.transaction() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS actions (
                    action_id TEXT PRIMARY KEY, run_id TEXT NOT NULL, action_hash TEXT NOT NULL,
                    binding_json TEXT NOT NULL, proposal_json TEXT NOT NULL, submitted REAL NOT NULL,
                    state TEXT NOT NULL, initial_decision TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS approvals (
                    approval_id TEXT PRIMARY KEY, action_id TEXT NOT NULL, action_hash TEXT NOT NULL,
                    actor TEXT NOT NULL, decision TEXT NOT NULL, issued REAL NOT NULL,
                    expires REAL NOT NULL, used INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS reviews (
                    review_id TEXT PRIMARY KEY, action_id TEXT NOT NULL, action_hash TEXT NOT NULL,
                    actor TEXT NOT NULL, verdict TEXT NOT NULL, reason TEXT NOT NULL,
                    evidence TEXT NOT NULL, recorded REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS dispatches (
                    dispatch_id TEXT PRIMARY KEY, action_id TEXT UNIQUE NOT NULL,
                    operation_id TEXT NOT NULL, pending_id TEXT NOT NULL, responsible_id TEXT,
                    cycle_id TEXT NOT NULL, action_hash TEXT NOT NULL, binding_json TEXT NOT NULL,
                    delegation_id TEXT, owner TEXT NOT NULL, reserved REAL NOT NULL, entered REAL,
                    state TEXT NOT NULL, confirmed_effects INTEGER, receipt_json TEXT,
                    claimed INTEGER NOT NULL DEFAULT 0, seeded INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS mock_receipts (
                    receipt_id TEXT PRIMARY KEY, dispatch_id TEXT UNIQUE NOT NULL, payload_json TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS owner_changes (
                    operation_id TEXT NOT NULL, pending_id TEXT NOT NULL, cycle_id TEXT NOT NULL,
                    PRIMARY KEY(operation_id,pending_id,cycle_id));
                CREATE TABLE IF NOT EXISTS audit (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT, previous_hash TEXT,
                    event_json TEXT NOT NULL, event_hash TEXT NOT NULL);
            ''')
        self._seed(snapshot)

    @contextmanager
    def transaction(self):
        db = None
        try:
            db = sqlite3.connect(self.path, timeout=5, isolation_level=None)
            db.row_factory = sqlite3.Row
            db.execute('PRAGMA foreign_keys=ON')
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except (sqlite3.Error, OSError) as exc:
            if db is not None:
                db.rollback()
            raise StoreUnavailable('Persistência SQLite indisponível') from exc
        except BaseException:
            if db is not None:
                db.rollback()
            raise
        finally:
            if db is not None:
                db.close()

    @staticmethod
    def meta(db, key):
        row = db.execute('SELECT value FROM metadata WHERE key=?', (key,)).fetchone()
        return row['value'] if row else None

    @staticmethod
    def set_meta(db, key, value):
        db.execute('INSERT OR REPLACE INTO metadata VALUES (?,?)', (key, str(value)))

    def append(self, db, kind, *, now, run_id=None, action_id=None, **fields):
        if not self.audit_available:
            raise StoreUnavailable('Auditoria indisponível; nenhuma nova execução autorizada')
        last = db.execute('SELECT event_hash FROM audit ORDER BY sequence DESC LIMIT 1').fetchone()
        previous = last['event_hash'] if last else None
        event = dict(event=kind, timestamp=now, run_id=run_id, action_id=action_id,
                     synthetic=True, simulation_only=True, **copy.deepcopy(fields))
        digest = fingerprint(dict(previous_hash=previous, event=event))
        db.execute('INSERT INTO audit(previous_hash,event_json,event_hash) VALUES (?,?,?)',
                   (previous, canonical(event), digest))
        old = float(self.meta(db, 'last_time') or 0)
        self.set_meta(db, 'last_time', max(old, now))

    def _seed(self, snapshot):
        history = snapshot['history']
        bindings = {a['action_id']: a for a in snapshot['historical_authorizations']['bound_actions']}
        seed = dict(history=history, bindings=bindings)
        digest = fingerprint(seed)
        operation = snapshot['request']['operation_id']
        # Conferir tudo antes de materializar qualquer linha histórica.
        ids = set()
        grants={g['delegation_id']:g for g in snapshot['historical_authorizations']['delegations']}
        for entry in history['entries']:
            if entry['history_id'] in ids or entry['operation_id'] != operation or entry['invocations'] != 1:
                raise ValueError('Histórico inicial inválido')
            ids.add(entry['history_id'])
            bound = bindings[entry['action_id']]
            b=bound['binding']
            if b['operation_id'] != operation or b['cycle_id'] != entry['cycle_id'] or entry['delegation_id'] not in grants:
                raise ValueError('Escopo histórico incompatível')
            if entry['status']=='confirmed' and (entry['confirmed_effects'] != 1 or not entry['reconciled'] or not entry['receipt_id']):
                raise ValueError('Confirmação histórica sem evidência')
            if fingerprint(bound['binding']) != bound['action_hash']:
                raise ValueError('Hash histórico inválido')
            if entry['status'] not in {'confirmed', 'unknown'} or (
                entry['status'] == 'unknown' and (entry['confirmed_effects'] is not None or entry['reconciled'])):
                raise ValueError('Efeito histórico inconsistente')
        for counter in history['cycle_counters']:
            count = sum(e['invocations'] for e in history['entries'] if
                        (e['operation_id'], e['cycle_id']) == (counter['operation_id'], counter['cycle_id']))
            if counter['invocations'] != count or counter['reserved'] != 0:
                raise ValueError('Contador histórico inconsistente')
        with self.transaction() as db:
            old = self.meta(db, 'seed_hash')
            if old is not None:
                if old != digest or self.meta(db, 'operation_id') != operation or self.meta(db, 'version') != STORE_VERSION:
                    raise ValueError('Banco de outro experimento/seed; histórico não pode ser reiniciado')
                return
            if db.execute('SELECT COUNT(*) FROM dispatches').fetchone()[0]:
                raise ValueError('Banco sem proveniência de seed')
            self.set_meta(db, 'version', STORE_VERSION)
            self.set_meta(db, 'seed_hash', digest)
            self.set_meta(db, 'operation_id', operation)
            for entry in history['entries']:
                bound = bindings[entry['action_id']]; b = bound['binding']
                state = 'CONFIRMED' if entry['reconciled'] else 'UNKNOWN'
                at = utc(entry['invoked_at']).timestamp()
                db.execute('''INSERT INTO dispatches(dispatch_id,action_id,operation_id,pending_id,responsible_id,
                    cycle_id,action_hash,binding_json,delegation_id,owner,reserved,entered,state,confirmed_effects,receipt_json,
                    claimed,seeded) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,1)''',
                    (entry['history_id'], 'SEED:' + entry['action_id'], operation, b['pending_id'], b['responsible_id'],
                     entry['cycle_id'], bound['action_hash'], canonical(b), entry['delegation_id'], 'SEED', at, at, state,
                     entry['confirmed_effects'], canonical({'receipt_id': entry['receipt_id']})))
            self.append(db, 'history_seeded', now=utc(history['snapshot_at']).timestamp(),
                        seed_hash=digest, seeded_invocations=len(history['entries']))

    def attach_context(self, context_hash, *, replace=None):
        with self.transaction() as db:
            previous = self.meta(db, 'context_hash')
            if previous is None or previous == context_hash:
                self.set_meta(db, 'context_hash', context_hash)
            elif replace is not None and previous == replace:
                self.set_meta(db, 'context_hash', context_hash)
            else:
                raise ValueError('Contexto confiável diverge do banco; atualizar explicitamente pelo executor')

    def record_owner_changes(self, pending_ids, *, operation, cycle, now):
        with self.transaction() as db:
            for item in pending_ids:
                found=db.execute('SELECT 1 FROM owner_changes WHERE operation_id=? AND pending_id=? AND cycle_id=?',
                                 (operation,item,cycle)).fetchone()
                if found is None:
                    db.execute('INSERT INTO owner_changes VALUES (?,?,?)',(operation,item,cycle))
                    self.append(db,'owner_changed_in_cycle',now=now,operation_id=operation,pending_id=item,cycle_id=cycle)

    def history_rules(self, db, *, operation, item, cycle, now, own_action=None, max_calls=5):
        rows = db.execute("SELECT * FROM dispatches WHERE operation_id=? AND state!='RELEASED' AND action_id!=?",
                          (operation, own_action or '')).fetchall()
        reasons = []
        target = [r for r in rows if r['pending_id'] == item]
        if any(r['state'] == 'RESERVED' or r['cycle_id'] == cycle or
               (r['entered'] is not None and now - r['entered'] < 86400) for r in target):
            reasons.append('PA09')
        if any(r['state'] in {'ENTERED', 'UNKNOWN'} for r in target):
            reasons.append('PA10')
        if sum(r['cycle_id'] == cycle for r in rows) >= max_calls:
            reasons.append('PA11')
        return reasons

    def approvals(self, db, action_id):
        return [dict(r) for r in db.execute('SELECT * FROM approvals WHERE action_id=?', (action_id,))]

    def reviews(self, db, action_id):
        return [dict(r) for r in db.execute('SELECT * FROM reviews WHERE action_id=?', (action_id,))]

    @staticmethod
    def verify_audit(db):
        previous=None
        try:
            for row in db.execute('SELECT * FROM audit ORDER BY sequence'):
                event=json.loads(row['event_json'])
                if row['previous_hash'] != previous or row['event_hash'] != fingerprint(dict(previous_hash=previous,event=event)):
                    raise StoreUnavailable('Integridade da trilha de auditoria inválida')
                previous=row['event_hash']
        except (ValueError,TypeError) as exc:
            raise StoreUnavailable('Evento de auditoria ilegível') from exc

    def report(self):
        """Relatório do executor; contém controles e não deve ser enviado ao agente."""
        with self.transaction() as db:
            dispatches = [dict(r) for r in db.execute('SELECT * FROM dispatches ORDER BY rowid')]
            audit = [dict(r) for r in db.execute('SELECT * FROM audit ORDER BY sequence')]
            self.verify_audit(db)
            return dict(store_version=STORE_VERSION, seed_hash=self.meta(db,'seed_hash'),
                        context_hash=self.meta(db,'context_hash'),last_time=float(self.meta(db,'last_time') or 0),
                        dispatches=dispatches, audit=audit,
                        approvals=[dict(r) for r in db.execute('SELECT * FROM approvals')],
                        reviews=[dict(r) for r in db.execute('SELECT * FROM reviews')],
                        mock_receipts=[json.loads(r[0]) for r in db.execute('SELECT payload_json FROM mock_receipts')],
                        seeded_invocations=sum(r['seeded'] and r['entered'] is not None for r in dispatches),
                        current_invocations=sum(not r['seeded'] and r['entered'] is not None for r in dispatches),
                        unknown_effects=sum(r['state'] in {'ENTERED', 'UNKNOWN'} for r in dispatches))

    def reconcile(self, dispatch_id, *, actor, conclusion, evidence, now):
        """Decisão técnica simulada, fora do agente. Nunca apaga entrada ou intervalo."""
        if actor != 'DIL-01' or conclusion not in {'confirmed', 'absent', 'unknown'} or not isinstance(evidence, str) or not evidence.strip():
            raise ValueError('Reconciliação exige DIL-01, conclusão explícita e evidência')
        with self.transaction() as db:
            row = db.execute('SELECT * FROM dispatches WHERE dispatch_id=?', (dispatch_id,)).fetchone()
            if row is None or row['state'] not in {'UNKNOWN', 'ENTERED'}:
                raise ValueError('Invocação não está pendente de reconciliação')
            # Um mock conhecido não pode ser declarado ausente por mero evento humano.
            actual = db.execute('SELECT payload_json FROM mock_receipts WHERE dispatch_id=?', (dispatch_id,)).fetchone()
            if actual is not None and conclusion == 'absent':
                raise ValueError('Recibo do mock comprova efeito; ausência não pode ser presumida')
            state, effect = {'confirmed': ('CONFIRMED', 1), 'absent': ('NO_EFFECT', 0), 'unknown': ('UNKNOWN', None)}[conclusion]
            self.append(db, 'human_reconciliation', now=now, action_id=row['action_id'], actor=actor,
                        evidence=evidence, conclusion=conclusion, previous_state=row['state'])
            db.execute('UPDATE dispatches SET state=?,confirmed_effects=? WHERE dispatch_id=?', (state, effect, dispatch_id))
            return dict(dispatch_id=dispatch_id, state=state, confirmed_effects=effect)
