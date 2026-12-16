// Test cases for coding-standard.yml. Each ruleid line must match and each ok line must not.
package main

import (
	"crypto/md5"
	"crypto/sha256"
	"crypto/tls"
	"database/sql"
	"fmt"
	"net/http"
	"os/exec"
)

func commands(input string) {
	// ruleid: kestrel-go-shell
	exec.Command("sh", "-c", "ls "+input)
	// ok: kestrel-go-shell
	exec.Command("/usr/bin/ls", input)
}

func queries(db *sql.DB, name string) {
	// ruleid: kestrel-go-sql-concat
	db.Query("SELECT * FROM tracks WHERE name = '" + name + "'")
	// ruleid: kestrel-go-sql-concat
	db.Exec(fmt.Sprintf("DELETE FROM tracks WHERE name = '%s'", name))
	// ok: kestrel-go-sql-concat
	db.Query("SELECT * FROM tracks WHERE name = $1", name)
}

func transport() {
	// ruleid: kestrel-go-tls-verify
	_ = &tls.Config{MinVersion: tls.VersionTLS13, InsecureSkipVerify: true}
	// ok: kestrel-go-tls-verify
	_ = &tls.Config{MinVersion: tls.VersionTLS13}
}

func hashes(data []byte) {
	// ruleid: kestrel-go-weak-hash
	md5.Sum(data)
	// ok: kestrel-go-weak-hash
	sha256.Sum256(data)
}

func handler(w http.ResponseWriter, r *http.Request) {
	err := r.ParseForm()
	if err != nil {
		// ruleid: kestrel-go-error-to-client
		http.Error(w, err.Error(), http.StatusBadRequest)
		// ok: kestrel-go-error-to-client
		http.Error(w, "The request could not be processed. Reference: "+r.Header.Get("X-Correlation-ID"), http.StatusBadRequest)
	}
}
