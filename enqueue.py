#!/usr/bin/env python3
"""Dépose un message privé dans la file d'envoi du bot Formation Jules Ferry."""
import argparse
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from queue import db


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--username", help="Pseudo Discord exact du membre")
    p.add_argument("--user-id", help="ID Discord du membre")
    p.add_argument("--kind", default="message", choices=["code", "attestation", "fin-formation", "message", "test"])
    p.add_argument("--message", help="Texte du message privé")
    p.add_argument("--message-file", help="Fichier contenant le texte du MP")
    p.add_argument("--list", action="store_true", help="Afficher la file d'envoi")
    args = p.parse_args()
    conn = db()
    if args.list:
        rows = conn.execute("SELECT id, kind, discord_username, discord_user_id, status, attempts, last_error, created_at, sent_at FROM outbox ORDER BY id DESC LIMIT 50").fetchall()
        if not rows:
            print("File vide.")
        for r in rows:
            who = r["discord_username"] or r["discord_user_id"]
            print(f"#{r['id']} [{r['status']}] {r['kind']} -> {who} (essais {r['attempts']}, créé {r['created_at']}" + (f", envoyé {r['sent_at']}" if r["sent_at"] else "") + (f", erreur : {r['last_error']}" if r["last_error"] else "") + ")")
        return 0
    if not (args.username or args.user_id):
        p.error("--username ou --user-id est requis")
    message = args.message
    if args.message_file:
        message = Path(args.message_file).read_text(encoding="utf-8")
    if not message or not message.strip():
        p.error("--message ou --message-file est requis")
    if len(message) > 2000:
        p.error("Message trop long pour Discord (2000 caractères max)")
    cur = conn.execute("INSERT INTO outbox (discord_user_id, discord_username, message, kind, created_at) VALUES (?, ?, ?, ?, ?)", (args.user_id, args.username, message.strip(), args.kind, datetime.now(timezone.utc).isoformat(timespec="seconds")))
    conn.commit()
    print(f"Message #{cur.lastrowid} déposé dans la file ({args.kind} -> {args.username or args.user_id}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
