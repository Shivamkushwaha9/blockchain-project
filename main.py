import hashlib
import time
import json
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext


class Block:
    def __init__(self, index, timestamp, transactions, previous_hash=''):
        self.index = index
        self.timestamp = timestamp
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = f"{self.index}{self.previous_hash}{self.timestamp}{json.dumps(self.transactions)}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty):
        target = '0' * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        return self.nonce


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.difficulty = 2
        self.pending_transactions = []
        self.mining_reward = 10
        self.wallets = {
            'Alice': 100,
            'Bob': 100,
            'Charlie': 50
        }

    def create_genesis_block(self):
        return Block(0, time.time(), [{'from': 'Genesis', 'to': 'System', 'amount': 0}], '0')

    def get_latest_block(self):
        return self.chain[-1]

    def mine_pending_transactions(self, mining_reward_address):
        block = Block(
            len(self.chain),
            time.time(),
            self.pending_transactions.copy(),
            self.get_latest_block().hash
        )
        
        nonce = block.mine_block(self.difficulty)
        self.chain.append(block)

        # Process transactions
        for tx in self.pending_transactions:
            if tx['from'] != 'Mining Reward':
                self.wallets[tx['from']] -= tx['amount']
            if tx['to'] not in self.wallets:
                self.wallets[tx['to']] = 0
            self.wallets[tx['to']] += tx['amount']

        # Add mining reward
        self.pending_transactions = [
            {'from': 'Mining Reward', 'to': mining_reward_address, 'amount': self.mining_reward}
        ]
        
        if mining_reward_address not in self.wallets:
            self.wallets[mining_reward_address] = 0
        self.wallets[mining_reward_address] += self.mining_reward
        
        return nonce

    def create_transaction(self, sender, recipient, amount):
        if sender not in self.wallets or self.wallets[sender] < amount:
            return False, 'Insufficient balance'
        
        self.pending_transactions.append({
            'from': sender,
            'to': recipient,
            'amount': amount,
            'timestamp': time.time()
        })
        return True, 'Transaction added to pending pool'

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            if current_block.hash != current_block.calculate_hash():
                return False

            if current_block.previous_hash != previous_block.hash:
                return False
        return True

    def create_wallet(self, name):
        if name in self.wallets:
            return False, 'Wallet already exists'
        self.wallets[name] = 0
        return True, f'Wallet "{name}" created successfully'


class CryptoSimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CryptoSim - Mini Cryptocurrency Simulator")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1a1a2e')
        
        self.blockchain = Blockchain()
        self.selected_wallet = 'Alice'
        
        self.setup_styles()
        self.create_widgets()
        self.update_display()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', font=('Arial', 24, 'bold'), background='#1a1a2e', foreground='#eee')
        style.configure('Header.TLabel', font=('Arial', 14, 'bold'), background='#16213e', foreground='#eee')
        style.configure('Info.TLabel', font=('Arial', 10), background='#16213e', foreground='#bbb')
        style.configure('Wallet.TButton', font=('Arial', 10, 'bold'), padding=10)
        style.configure('Action.TButton', font=('Arial', 11, 'bold'), padding=10)
        style.configure('TNotebook', background='#1a1a2e', borderwidth=0)
        style.configure('TNotebook.Tab', font=('Arial', 11, 'bold'), padding=[20, 10])

    def create_widgets(self):
        # Title
        title_frame = tk.Frame(self.root, bg='#1a1a2e')
        title_frame.pack(pady=20)
        
        title = ttk.Label(title_frame, text="🪙 CryptoSim", style='Title.TLabel')
        title.pack()
        
        subtitle = ttk.Label(title_frame, text="Learn Blockchain Through Simulation", 
                            font=('Arial', 10), background='#1a1a2e', foreground='#888')
        subtitle.pack()

        # Notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=10)

        # Create tabs
        self.create_wallet_tab()
        self.create_blockchain_tab()
        self.create_mining_tab()

    def create_wallet_tab(self):
        wallet_frame = tk.Frame(self.notebook, bg='#16213e')
        self.notebook.add(wallet_frame, text='💼 Wallets')

        # Left side - Wallets
        left_frame = tk.Frame(wallet_frame, bg='#16213e')
        left_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)

        ttk.Label(left_frame, text="Wallets", style='Header.TLabel').pack(anchor='w', pady=(0, 10))

        self.wallet_listbox = tk.Listbox(left_frame, font=('Arial', 11), bg='#0f3460', fg='#eee',
                                         selectbackground='#e94560', selectforeground='#fff',
                                         height=8, borderwidth=0, highlightthickness=0)
        self.wallet_listbox.pack(fill='both', expand=True)
        self.wallet_listbox.bind('<<ListboxSelect>>', self.on_wallet_select)

        # Create wallet section
        create_frame = tk.Frame(left_frame, bg='#16213e')
        create_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Label(create_frame, text="Create New Wallet:", style='Info.TLabel').pack(anchor='w')
        
        entry_frame = tk.Frame(create_frame, bg='#16213e')
        entry_frame.pack(fill='x', pady=(5, 0))
        
        self.new_wallet_entry = tk.Entry(entry_frame, font=('Arial', 11), bg='#0f3460', fg='#eee',
                                         insertbackground='#eee', borderwidth=0)
        self.new_wallet_entry.pack(side='left', fill='x', expand=True, ipady=5)
        
        create_btn = tk.Button(entry_frame, text="Create", command=self.create_wallet,
                              bg='#2ecc71', fg='white', font=('Arial', 10, 'bold'),
                              borderwidth=0, padx=15, cursor='hand2')
        create_btn.pack(side='left', padx=(5, 0))

        # Right side - Transactions
        right_frame = tk.Frame(wallet_frame, bg='#16213e')
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        ttk.Label(right_frame, text="Send Transaction", style='Header.TLabel').pack(anchor='w', pady=(0, 10))

        # From wallet
        ttk.Label(right_frame, text="From (Selected Wallet):", style='Info.TLabel').pack(anchor='w', pady=(5, 2))
        self.from_label = tk.Label(right_frame, text="", font=('Arial', 11, 'bold'),
                                   bg='#e94560', fg='white', pady=8, borderwidth=0)
        self.from_label.pack(fill='x', pady=(0, 10))

        # To wallet
        ttk.Label(right_frame, text="To:", style='Info.TLabel').pack(anchor='w', pady=(5, 2))
        self.to_combo = ttk.Combobox(right_frame, font=('Arial', 11), state='readonly')
        self.to_combo.pack(fill='x', pady=(0, 10), ipady=5)

        # Amount
        ttk.Label(right_frame, text="Amount:", style='Info.TLabel').pack(anchor='w', pady=(5, 2))
        self.amount_entry = tk.Entry(right_frame, font=('Arial', 11), bg='#0f3460', fg='#eee',
                                     insertbackground='#eee', borderwidth=0)
        self.amount_entry.pack(fill='x', pady=(0, 10), ipady=5)

        # Send button
        send_btn = tk.Button(right_frame, text="Send Transaction", command=self.send_transaction,
                            bg='#3498db', fg='white', font=('Arial', 12, 'bold'),
                            borderwidth=0, pady=10, cursor='hand2')
        send_btn.pack(fill='x', pady=(10, 0))

        # Pending transactions
        ttk.Label(right_frame, text="Pending Transactions:", style='Info.TLabel').pack(anchor='w', pady=(15, 5))
        
        self.pending_text = scrolledtext.ScrolledText(right_frame, font=('Courier', 9),
                                                      bg='#0f3460', fg='#eee',
                                                      height=8, borderwidth=0, wrap='word')
        self.pending_text.pack(fill='both', expand=True)

    def create_blockchain_tab(self):
        blockchain_frame = tk.Frame(self.notebook, bg='#16213e')
        self.notebook.add(blockchain_frame, text='⛓️ Blockchain')

        # Header with validation status
        header_frame = tk.Frame(blockchain_frame, bg='#16213e')
        header_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(header_frame, text="Blockchain Explorer", style='Header.TLabel').pack(side='left')
        
        self.validation_label = tk.Label(header_frame, text="", font=('Arial', 10, 'bold'),
                                        bg='#2ecc71', fg='white', padx=15, pady=5, borderwidth=0)
        self.validation_label.pack(side='right')

        # Blockchain display
        self.blockchain_text = scrolledtext.ScrolledText(blockchain_frame, font=('Courier', 9),
                                                         bg='#0f3460', fg='#eee',
                                                         borderwidth=0, wrap='word')
        self.blockchain_text.pack(fill='both', expand=True, padx=10, pady=(0, 10))

    def create_mining_tab(self):
        mining_frame = tk.Frame(self.notebook, bg='#16213e')
        self.notebook.add(mining_frame, text='⛏️ Mining')

        # Left side - Mining info
        left_frame = tk.Frame(mining_frame, bg='#16213e')
        left_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)

        ttk.Label(left_frame, text="Mining Information", style='Header.TLabel').pack(anchor='w', pady=(0, 10))

        info_frame = tk.Frame(left_frame, bg='#0f3460')
        info_frame.pack(fill='both', expand=True, pady=(0, 10))

        self.mining_info_text = scrolledtext.ScrolledText(info_frame, font=('Arial', 11),
                                                          bg='#0f3460', fg='#eee',
                                                          height=10, borderwidth=0, wrap='word')
        self.mining_info_text.pack(fill='both', expand=True, padx=10, pady=10)

        # Mine button
        self.mine_button = tk.Button(left_frame, text="⛏️ Mine Block", command=self.mine_block,
                                     bg='#2ecc71', fg='white', font=('Arial', 14, 'bold'),
                                     borderwidth=0, pady=15, cursor='hand2')
        self.mine_button.pack(fill='x')

        # Right side - How mining works
        right_frame = tk.Frame(mining_frame, bg='#16213e')
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        ttk.Label(right_frame, text="How Mining Works", style='Header.TLabel').pack(anchor='w', pady=(0, 10))

        info_box = tk.Frame(right_frame, bg='#0f3460')
        info_box.pack(fill='both', expand=True)

        how_it_works = """
Mining is the process of adding new blocks to the blockchain:

1. Transactions are collected in a pending pool

2. A miner creates a new block with these transactions

3. The miner finds a nonce that makes the hash start 
   with the required number of zeros (difficulty)

4. This requires computational work (Proof-of-Work)

5. Once found, the block is added to the chain

6. The miner receives a reward for their work

Current Reward: 10 coins per block
Difficulty: 2 leading zeros

The more difficult the puzzle, the more secure 
the blockchain becomes!
        """

        info_label = tk.Label(info_box, text=how_it_works, font=('Arial', 10),
                            bg='#0f3460', fg='#bbb', justify='left', padx=15, pady=15)
        info_label.pack(fill='both', expand=True)

    def on_wallet_select(self, event):
        selection = self.wallet_listbox.curselection()
        if selection:
            wallet_info = self.wallet_listbox.get(selection[0])
            self.selected_wallet = wallet_info.split(':')[0].strip()
            self.update_display()

    def create_wallet(self):
        name = self.new_wallet_entry.get().strip()
        if not name:
            messagebox.showwarning("Error", "Please enter a wallet name")
            return
        
        success, message = self.blockchain.create_wallet(name)
        if success:
            messagebox.showinfo("Success", message)
            self.new_wallet_entry.delete(0, tk.END)
            self.update_display()
        else:
            messagebox.showerror("Error", message)

    def send_transaction(self):
        recipient = self.to_combo.get()
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
            return

        success, message = self.blockchain.create_transaction(self.selected_wallet, recipient, amount)
        if success:
            messagebox.showinfo("Success", message)
            self.amount_entry.delete(0, tk.END)
            self.update_display()
        else:
            messagebox.showerror("Error", message)

    def mine_block(self):
        if not self.blockchain.pending_transactions:
            messagebox.showwarning("No Transactions", "No pending transactions to mine")
            return

        self.mine_button.config(state='disabled', text="⛏️ Mining...")
        self.root.update()

        start_time = time.time()
        nonce = self.blockchain.mine_pending_transactions(self.selected_wallet)
        elapsed_time = time.time() - start_time

        self.mine_button.config(state='normal', text="⛏️ Mine Block")
        
        messagebox.showinfo("Block Mined!", 
                          f"Block mined successfully!\n\n"
                          f"Nonce: {nonce}\n"
                          f"Time: {elapsed_time:.2f} seconds\n"
                          f"Reward: {self.blockchain.mining_reward} coins")
        self.update_display()

    def update_display(self):
        # Update wallet listbox
        self.wallet_listbox.delete(0, tk.END)
        for wallet, balance in self.blockchain.wallets.items():
            self.wallet_listbox.insert(tk.END, f"{wallet}: {balance:.2f} coins")
            if wallet == self.selected_wallet:
                self.wallet_listbox.selection_set(tk.END)

        # Update from label
        balance = self.blockchain.wallets.get(self.selected_wallet, 0)
        self.from_label.config(text=f"{self.selected_wallet} - {balance:.2f} coins")

        # Update to combo
        recipients = [w for w in self.blockchain.wallets.keys() if w != self.selected_wallet]
        self.to_combo['values'] = recipients
        if recipients and not self.to_combo.get():
            self.to_combo.set(recipients[0])

        # Update pending transactions
        self.pending_text.delete('1.0', tk.END)
        if self.blockchain.pending_transactions:
            for tx in self.blockchain.pending_transactions:
                self.pending_text.insert(tk.END, 
                    f"{tx['from']} → {tx['to']}: {tx['amount']} coins\n")
        else:
            self.pending_text.insert(tk.END, "No pending transactions")

        # Update blockchain display
        self.blockchain_text.delete('1.0', tk.END)
        for block in self.blockchain.chain:
            self.blockchain_text.insert(tk.END, f"\n{'='*60}\n")
            self.blockchain_text.insert(tk.END, f"BLOCK #{block.index}\n")
            self.blockchain_text.insert(tk.END, f"{'='*60}\n")
            self.blockchain_text.insert(tk.END, f"Hash: {block.hash}\n")
            self.blockchain_text.insert(tk.END, f"Previous Hash: {block.previous_hash}\n")
            self.blockchain_text.insert(tk.END, f"Nonce: {block.nonce}\n")
            self.blockchain_text.insert(tk.END, f"Timestamp: {datetime.fromtimestamp(block.timestamp).strftime('%Y-%m-%d %H:%M:%S')}\n")
            self.blockchain_text.insert(tk.END, f"\nTransactions:\n")
            for tx in block.transactions:
                self.blockchain_text.insert(tk.END, 
                    f"  {tx['from']} → {tx['to']}: {tx['amount']} coins\n")

        # Update validation status
        is_valid = self.blockchain.is_chain_valid()
        self.validation_label.config(
            text="✓ Valid Chain" if is_valid else "✗ Invalid Chain",
            bg='#2ecc71' if is_valid else '#e74c3c'
        )

        # Update mining info
        self.mining_info_text.delete('1.0', tk.END)
        self.mining_info_text.insert(tk.END, f"Difficulty: {self.blockchain.difficulty} leading zeros\n\n")
        self.mining_info_text.insert(tk.END, f"Mining Reward: {self.blockchain.mining_reward} coins\n\n")
        self.mining_info_text.insert(tk.END, f"Pending Transactions: {len(self.blockchain.pending_transactions)}\n\n")
        self.mining_info_text.insert(tk.END, f"Mining Wallet: {self.selected_wallet}\n\n")
        self.mining_info_text.insert(tk.END, f"Blockchain Length: {len(self.blockchain.chain)} blocks\n\n")
        self.mining_info_text.insert(tk.END, f"Total Wallets: {len(self.blockchain.wallets)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = CryptoSimulatorGUI(root)
    root.mainloop()