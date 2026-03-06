"""
AegisAI — Terminal Demo Script
Processes a transaction CSV and displays a formatted summary in the terminal.
"""

import json
import sys
import csv
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from aegis_engine.pipeline import DetectionPipeline


def main():
    # Use demo data if no file provided
    if len(sys.argv) > 1:
        csv_path = Path(sys.argv[1])
    else:
        csv_path = Path(__file__).parent / "data" / "demo_transactions.csv"

    if not csv_path.exists():
        print(f"ERROR: CSV file not found at: {csv_path}")
        sys.exit(1)

    print(f"\n{'='*80}")
    print(f"  AEGIS AI — TRANSACTION ANALYSIS ENGINE")
    print(f"{'='*80}")
    print(f"  Loading Data: {csv_path.name}")

    pipeline = DetectionPipeline()
    
    try:
        # 1. Read transactions for display
        transactions = []
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            transactions = list(reader)
            f.seek(0)
            csv_content = f.read()
        
        # 2. Run Detection Engine
        result = pipeline.run_from_csv(csv_content)
        
        # Map suspicious accounts for quick lookup
        suspicious_map = {a.account_id: a for a in result.suspicious_accounts}

        # 3. Display Transaction Table
        print(f"\n  {'ID':<10} | {'SENDER':<12} | {'RECEIVER':<12} | {'AMOUNT':<10} | {'STATUS'}")
        print(f"  {'-'*76}")
        
        for txn in transactions:
            sid = txn['sender_id']
            rid = txn['receiver_id']
            status = " [OK] "
            
            # If sender or receiver is in a flagged ring
            if sid in suspicious_map or rid in suspicious_map:
                status = "![FLAGGED]!"
            
            print(f"  {txn['transaction_id']:<10} | {sid:<12} | {rid:<12} | {txn['amount']:<10} | {status}")

        # 4. Display Summary Findings
        print(f"\n{'='*80}")
        print(f"  DETECTION SUMMARY")
        print(f"{'='*80}")
        print(f"  Total Transactions:          {len(transactions)}")
        print(f"  Accounts Analyzed:           {result.summary['total_accounts_analyzed']}")
        print(f"  Suspicious Accounts Found:   {result.summary['suspicious_accounts_flagged']}")
        print(f"  Fraud Rings (Cycles/Chains): {result.summary['fraud_rings_detected']}")
        print(f"{'='*80}")

        if result.fraud_rings:
            print(f"\n  IDENTIFIED ANOMALIES:")
            for ring in result.fraud_rings:
                print(f"  [!] {ring.pattern_type.upper()} Ring Found (ID: {ring.ring_id})")
                print(f"      Risk Score: {ring.risk_score}")
                print(f"      Involved:   {', '.join(ring.member_accounts)}")
        
        print(f"\n{'='*80}\n")

    except Exception as e:
        print(f"ERROR during processing: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
