#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed May  6 00:09:40 2026

@author: chengyu0304
"""

import hashlib
import time
import random

ATTACK_MODE = True
ATTACK_RATE = 0.3

# =========================
# 全域設定
# =========================
XOR_KEY = 0x5A
blockchain = []

# 模擬金鑰
PRIVATE_KEY = "server_secret_key"
PUBLIC_KEY = "server_public_key"

# =========================
# XOR 加密
# =========================
def xor_encrypt(text, key):
    return "".join(chr(ord(c) ^ key) for c in text)

# =========================
# SHA-256（真實）
# =========================
def sha256(data):
    return hashlib.sha256(data.encode()).hexdigest()

# =========================
# 模擬簽章（類 Dilithium）
# =========================
def sign_message(message):
    return sha256(message + PRIVATE_KEY)

def verify_signature(message, signature):
    return sha256(message + PRIVATE_KEY) == signature

# ========================
# ATTACK (MITM)
# ========================
attack_triggered = False

if ATTACK_MODE and random.random() < ATTACK_RATE:
    attack_triggered = True
    
    #random attack
    attack_type = random.choice(["tamper_msg", "tamper_sig"])
    
    if attack_type == "tamper_msg":
        msg = msg + "_HACKED"
    
    elif attack_type == "tamper_sig":
        signature = signature[:-1] + "X"

# =========================
# 模擬 KEM（類 Saber）
# =========================
def kem_encapsulate():
    ct = str(random.randint(100000, 999999))
    shared_secret = sha256(ct)
    return ct, shared_secret

def kem_decapsulate(ct):
    return sha256(ct)

# =========================
# 建立區塊
# =========================
def create_block(packet):
    prev_hash = blockchain[-1]["hash"] if blockchain else "GENESIS"

    block = {
        "packet": packet,
        "prev_hash": prev_hash,
        "timestamp": time.time()
    }

    block["hash"] = sha256(str(block))
    return block

# =========================
# Raft 共識（模擬）
# =========================
def raft_consensus(block):
    nodes = ["Node1", "Node2", "Node3"]
    votes = 0

    for n in nodes:
        # 每個節點驗證 hash
        if "hash" in block:
            votes += 1

    return votes >= 2

# =========================
# 主流程
# =========================
def process_message(msg):

    print("\n========== SECURE SYSTEM ==========")

    # 1️⃣ 簽章
    signature = sign_message(msg)

    # 2️⃣ 驗證
    auth = verify_signature(msg, signature)
    print("\n[Attack Aimulate]")
    if attack_triggered:
        print("Attack Occur")
        print("Attack Type:", attack_type)
    else:
        print("No Attack")
    print("\n[Verify Result]")
    print("Success" if auth else "Failed")

    # 3️⃣ KEM
    ct, shared_secret_client = kem_encapsulate()
    shared_secret_server = kem_decapsulate(ct)
    # 模擬攻擊
    if random.random() < 0.3:
        msg = msg + "ATTACK"

    # 4️⃣ 加密
    cipher = xor_encrypt(msg, XOR_KEY)

    # 5️⃣ Hash
    integrity_hash = sha256(cipher)

    # 6️⃣ Packet
    packet = {
        "cipher": cipher,
        "hash": integrity_hash,
        "signature": signature,
        "ct": ct
    }

    # 7️⃣ 區塊
    block = create_block(packet)

    # 8️⃣ Raft
    consensus = raft_consensus(block)

    if consensus:
        blockchain.append(block)

    # =========================
    # 輸出
    # =========================
    print("\n[1] 原始訊息:", msg)

    print("\n[2] 簽章:")
    print(signature)

    print("\n[3] 身份驗證:", "✔ 成功" if auth else "✖ 失敗")

    print("\n[4] KEM:")
    print("CT:", ct)
    print("Shared Secret Match:",
          shared_secret_client == shared_secret_server)

    print("\n[5] 加密:")
    print(cipher)

    print("\n[6] 完整性 Hash:")
    print(integrity_hash)

    print("\n[7] 區塊:")
    print(block)

    print("\n[8] Raft 共識:",
          "✔ 通過" if consensus else "✖ 失敗")

    print("\n[9] 區塊鏈長度:", len(blockchain))
    print("==================================\n")


# =========================
# MAIN
# =========================
print("System Booting...")
time.sleep(1)

while True:
    try:
        msg = input("輸入訊息: ")

        if msg.strip() == "":
            print("不可為空\n")
            continue

        process_message(msg)

    except KeyboardInterrupt:
        print("\n系統關閉")
        break