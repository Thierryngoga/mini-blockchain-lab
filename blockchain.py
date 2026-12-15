import hashlib
import json
from dataclasses import dataclass
from time import perf_counter

@dataclass
class Block:
    index: int
    data: str
    previous_hash: str
    difficulty: int
    nonce: int = 0
    hash: str = ''

    def calculate_hash(self):
        payload = [self.index, self.data, self.previous_hash,
                   self.difficulty, self.nonce]
        return hashlib.sha256(json.dumps(payload).encode()).hexdigest()

    def mine(self):
        self.nonce = 0
        while True:
            self.hash = self.calculate_hash()
            if self.hash.startswith('0' * self.difficulty):
                return
            self.nonce += 1

def validate(chain, difficulty):
    previous = '0' * 64
    for index, block in enumerate(chain, 1):
        if (block.index != index or block.previous_hash != previous
                or block.difficulty != difficulty
                or block.hash != block.calculate_hash()
                or not block.hash.startswith('0' * difficulty)):
            return False
        previous = block.hash
    return bool(chain)

def main():
    chain = []
    for index, data in enumerate(['Genesis', 'Alice pays Bob 10',
                                  'Bob pays Carol 5'], 1):
        block = Block(index, data, chain[-1].hash if chain else '0'*64, 3)
        block.mine()
        chain.append(block)
        print(f'Block {index}: {block.data}; nonce={block.nonce}')
        print('Hash:', block.hash)
        print('Prev:', block.previous_hash)
    print('Valid before tampering:', validate(chain, 3))
    chain[1].data = 'Alice pays Bob 100'
    print('Valid after editing block 2:', validate(chain, 3))
    chain[1].mine()
    print('Remined block 2:', chain[1].hash)
    print('Block 3 previous hash:', chain[2].previous_hash)
    print('Valid after remining block 2:', validate(chain, 3))
    print('Difficulty | Seconds | Attempts | Hash')
    for difficulty in (3, 4, 5):
        block = Block(1, 'Benchmark', '0'*64, difficulty)
        start = perf_counter()
        block.mine()
        elapsed = perf_counter() - start
        print(f'{difficulty} | {elapsed:.6f} | {block.nonce+1} | {block.hash}')

if __name__ == '__main__':
    main()
