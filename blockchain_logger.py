import json
import hashlib
import time
import os
import tempfile
import logging
import sqlite3
from config import BLOCKCHAIN_NODES, LEDGER_FILE, LEDGER_BACKEND, LEDGER_DB

logger = logging.getLogger(__name__)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


class BlockchainLogger:
    def __init__(self):
        self.nodes = BLOCKCHAIN_NODES  # Simulated nodes
        self.backend = LEDGER_BACKEND
        if self.backend == 'sqlite':
            self.conn = sqlite3.connect(LEDGER_DB, check_same_thread=False)
            self._ensure_db()
        else:
            self.ledger = self.load_ledger()

    def load_ledger(self):
        if os.path.exists(LEDGER_FILE):
            try:
                with open(LEDGER_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                logger.exception("Failed to read ledger file; starting with empty ledger")
                return []
        return []

    def _ensure_db(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS blocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                idx INTEGER,
                timestamp REAL,
                previous_hash TEXT,
                hash TEXT,
                data TEXT
            )
            """
        )
        self.conn.commit()

    def save_ledger(self):
        """Atomically write the ledger to disk to reduce risk of corruption (JSON backend)."""
        if self.backend == 'sqlite':
            return
        dirpath = os.path.dirname(LEDGER_FILE) or '.'
        try:
            fd, tmp_path = tempfile.mkstemp(dir=dirpath)
            with os.fdopen(fd, 'w') as f:
                json.dump(self.ledger, f, indent=4)
            os.replace(tmp_path, LEDGER_FILE)
        except Exception:
            logger.exception("Failed to save ledger to disk")

    def hash_block(self, block):
        # Exclude 'hash' from the block data for hashing
        block_copy = {k: v for k, v in block.items() if k != 'hash'}
        block_string = json.dumps(block_copy, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def create_block(self, event_data):
        """
        Create a new block for the ledger.
        :param event_data: dict with event details (e.g., {'device_id': 'dev1', 'event': 'anomaly_detected', 'timestamp': time.time()})
        """
        if self.backend == 'sqlite':
            # Determine previous hash
            cur = self.conn.cursor()
            cur.execute('SELECT hash FROM blocks ORDER BY id DESC LIMIT 1')
            row = cur.fetchone()
            previous_hash = row[0] if row else '0'
            idx = 0
            cur.execute('SELECT COUNT(*) FROM blocks')
            cnt = cur.fetchone()
            if cnt:
                idx = cnt[0]
            block = {
                'index': idx,
                'timestamp': time.time(),
                'data': event_data,
                'previous_hash': previous_hash,
                'hash': ''
            }
            block['hash'] = self.hash_block(block)
            # Simulate consensus across nodes before committing
            if not self._simulate_consensus(block):
                logger.warning('Consensus failed; block not committed')
                return
            cur.execute('INSERT INTO blocks (idx, timestamp, previous_hash, hash, data) VALUES (?, ?, ?, ?, ?)',
                        (block['index'], block['timestamp'], block['previous_hash'], block['hash'], json.dumps(block['data'])))
            self.conn.commit()
            logger.info(f"Block {block['index']} logged (consensus): {event_data}")
            return

        previous_hash = self.ledger[-1]['hash'] if self.ledger else '0'
        block = {
            'index': len(self.ledger),
            'timestamp': time.time(),
            'data': event_data,
            'previous_hash': previous_hash,
            'hash': ''
        }
        block['hash'] = self.hash_block(block)
        self.ledger.append(block)
        self.save_ledger()
        logger.info(f"Block {block['index']} logged: {event_data}")

    def _simulate_consensus(self, block):
        """Deterministic consensus stub: simulate node votes based on block content.

        Returns True if majority of simulated nodes 'accept' the block. This is a stub for
        integration/testing; replace with real consensus in production.
        """
        block_string = json.dumps({k: v for k, v in block.items() if k != 'hash'}, sort_keys=True)
        accepts = 0
        total = max(1, self.nodes)
        for node in range(total):
            # Deterministic pseudo-random acceptance based on node and block content
            node_hash = hashlib.sha256((block_string + str(node)).encode()).hexdigest()
            score = int(node_hash[:8], 16) % 100
            # Simulate 80% acceptance threshold per node
            if score < 80:
                accepts += 1
        required = (total // 2) + 1
        logger.debug(f"Consensus simulated: {accepts}/{total} accepts (required {required})")
        return accepts >= required

    def verify_integrity(self):
        """
        Verify the tamper-proof nature of the ledger.
        :return: bool
        """
        if self.backend == 'sqlite':
            cur = self.conn.cursor()
            cur.execute('SELECT idx, timestamp, previous_hash, hash, data FROM blocks ORDER BY id')
            rows = cur.fetchall()
            # Reconstruct blocks
            blocks = []
            for r in rows:
                blocks.append({'index': r[0], 'timestamp': r[1], 'previous_hash': r[2], 'hash': r[3], 'data': json.loads(r[4])})
            for i in range(1, len(blocks)):
                if blocks[i]['previous_hash'] != blocks[i-1]['hash']:
                    return False
                if blocks[i]['hash'] != self.hash_block(blocks[i]):
                    return False
            return True

        for i in range(1, len(self.ledger)):
            if self.ledger[i]['previous_hash'] != self.ledger[i-1]['hash']:
                return False
            if self.ledger[i]['hash'] != self.hash_block(self.ledger[i]):
                return False
        return True

    def get_logs(self, device_id=None):
        """
        Retrieve logs, optionally filtered by device_id.
        """
        if self.backend == 'sqlite':
            cur = self.conn.cursor()
            if device_id:
                cur.execute('SELECT idx, timestamp, previous_hash, hash, data FROM blocks WHERE data LIKE ? ORDER BY id', (f'%"device_id": "{device_id}"%',))
            else:
                cur.execute('SELECT idx, timestamp, previous_hash, hash, data FROM blocks ORDER BY id')
            rows = cur.fetchall()
            blocks = []
            for r in rows:
                blocks.append({'index': r[0], 'timestamp': r[1], 'previous_hash': r[2], 'hash': r[3], 'data': json.loads(r[4])})
            return blocks

        if device_id:
            return [block for block in self.ledger if block['data'].get('device_id') == device_id]
        return self.ledger


if __name__ == "__main__":
    logger = BlockchainLogger()
    logger.create_block({'device_id': 'dev1', 'event': 'anomaly_detected', 'details': 'High CPU usage'})
    logger.create_block({'device_id': 'dev2', 'event': 'device_registered', 'details': 'ZTA auth success'})
    print("Ledger Integrity:", logger.verify_integrity())
    print("Logs for dev1:", logger.get_logs('dev1'))
