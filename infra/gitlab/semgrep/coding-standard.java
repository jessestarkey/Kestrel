// Test cases for coding-standard.yml. Each ruleid line must match and each ok line must not.
import java.io.InputStream;
import java.io.ObjectInputStream;
import java.security.MessageDigest;
import java.sql.Connection;
import java.sql.Statement;

class CodingStandard {
    void queries(Connection conn, Statement stmt, String name) throws Exception {
        // ruleid: kestrel-java-sql-concat
        stmt.executeQuery("SELECT * FROM tracks WHERE name = '" + name + "'");
        // ok: kestrel-java-sql-concat
        conn.prepareStatement("SELECT * FROM tracks WHERE name = ?");
    }

    void objects(InputStream in) throws Exception {
        // ruleid: kestrel-java-object-stream
        new ObjectInputStream(in);
    }

    void hashes() throws Exception {
        // ruleid: kestrel-java-weak-hash
        MessageDigest.getInstance("SHA-1");
        // ok: kestrel-java-weak-hash
        MessageDigest.getInstance("SHA-384");
    }
}
