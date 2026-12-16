// Test cases for coding-standard.yml. Each ruleid line must match and each ok line must not.
import * as child_process from "child_process";
import * as crypto from "crypto";
import * as https from "https";

export function commands(input: string): void {
  // ruleid: kestrel-ts-eval
  eval(input);
  // ruleid: kestrel-ts-eval
  new Function("a", input);
  // ruleid: kestrel-ts-child-process
  child_process.exec("ls " + input);
  // ok: kestrel-ts-child-process
  child_process.execFile("/usr/bin/ls", [input]);
}

export async function queries(db: any, name: string): Promise<void> {
  // ruleid: kestrel-ts-sql-template
  await db.query(`SELECT * FROM tracks WHERE name = '${name}'`);
  // ok: kestrel-ts-sql-template
  await db.query("SELECT * FROM tracks WHERE name = $1", [name]);
}

export function transport(): https.Agent {
  // ruleid: kestrel-ts-tls-verify
  return new https.Agent({ keepAlive: true, rejectUnauthorized: false });
}

export function hashes(data: string): void {
  // ruleid: kestrel-ts-weak-hash
  crypto.createHash("md5").update(data);
  // ok: kestrel-ts-weak-hash
  crypto.createHash("sha256").update(data);
}

export function onError(err: Error, req: any, res: any): void {
  // ruleid: kestrel-ts-error-stack
  res.status(500).send(err.stack);
  // ok: kestrel-ts-error-stack
  res.status(500).json({ message: "The request could not be processed.", reference: req.id });
}
