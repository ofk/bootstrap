# 契約とローカル環境の確認（2026-12-14）

## 認証と秘密

- [age](https://age-encryption.org/) 1.4.0 で一時鍵を作り [SOPS](https://getsops.io/docs/) 3.13.3 で合成 dotenv を暗号化。SOPS_AGE_KEY_FILE と exec-env で子だけが値を使え、親に残らないことを確認。鍵管理、受信者変更、子孫への伝播、ログ、復元は採用時に再検証。実アカウントや本番鍵は使用していない。
