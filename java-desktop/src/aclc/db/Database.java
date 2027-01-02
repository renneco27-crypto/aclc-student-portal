package aclc.db;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.Properties;

/**
 * Centralized JDBC connection helper for MySQL Server 8.4.
 *
 * Security rule:
 *   Database credentials are loaded from an external config file
 *   (config/db.properties, excluded from Git) or environment variables
 *   (ACLC_DB_URL, ACLC_DB_USER, ACLC_DB_PASSWORD) — NEVER hardcoded in UI code.
 */
public final class Database {

    private static final String DEFAULT_URL =
            "jdbc:mysql://localhost:3306/aclc_smis?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Manila";
    private static final String CONFIG_PATH = "config/db.properties";

    private static String url;
    private static String user;
    private static String password;
    private static boolean loaded = false;

    private Database() {}

    public static synchronized void loadConfig() {
        Properties props = new Properties();
        Path path = Path.of(CONFIG_PATH);
        if (Files.exists(path)) {
            try (InputStream in = Files.newInputStream(path)) {
                props.load(in);
            } catch (IOException ignored) {
                // Fall back to environment variables if file cannot be read.
            }
        }

        url = firstNonBlank(
                System.getenv("ACLC_DB_URL"),
                props.getProperty("db.url"),
                DEFAULT_URL
        );
        user = firstNonBlank(
                System.getenv("ACLC_DB_USER"),
                props.getProperty("db.user"),
                "root"
        );
        password = firstNonNull(
                System.getenv("ACLC_DB_PASSWORD"),
                props.getProperty("db.password"),
                ""
        );
        loaded = true;
    }

    public static Connection getConnection() throws SQLException {
        if (!loaded) {
            loadConfig();
        }
        try {
            Class.forName("com.mysql.cj.jdbc.Driver");
        } catch (ClassNotFoundException e) {
            throw new SQLException("MySQL Connector/J driver JAR missing from lib/.", e);
        }
        return DriverManager.getConnection(url, user, password);
    }

    /**
     * Tests connectivity cleanly without throwing. Called from SwingWorker
     * so the Swing Event Dispatch Thread (UI) never freezes on startup.
     */
    public static ConnectionResult testConnection() {
        loadConfig();
        try (Connection conn = getConnection()) {
            boolean ok = conn.isValid(3);
            if (ok) {
                String dbName = conn.getCatalog() == null ? "aclc_smis" : conn.getCatalog();
                return new ConnectionResult(true, "MySQL 8.4 Connected (" + dbName + ")");
            }
            return new ConnectionResult(false, "MySQL connection invalid");
        } catch (SQLException ex) {
            return new ConnectionResult(false, friendlySqlError(ex));
        }
    }

    /**
     * Translates MySQL vendor error codes into clear, user-friendly messages.
     */
    public static String friendlySqlError(SQLException ex) {
        int code = ex.getErrorCode();
        String state = ex.getSQLState() == null ? "" : ex.getSQLState();
        if (code == 1062) {
            return "Duplicate record: Student ID, email, or reference number already exists.";
        }
        if (code == 1451) {
            return "Cannot delete record because related rows still reference it.";
        }
        if (code == 1452) {
            return "Invalid reference: linked student or dues record does not exist.";
        }
        if (code == 3819) {
            return "Validation failed in MySQL CHECK constraint (check score, amount, or name).";
        }
        if (code == 1045) {
            return "Access denied: wrong MySQL username/password in config/db.properties.";
        }
        if (code == 1049) {
            return "Database 'aclc_smis' not found. Run sql/aclc_smis_mysql.sql first.";
        }
        if (state.startsWith("08") || code == 0) {
            return "Cannot reach MySQL Server on localhost:3306. Start MySQL84 service.";
        }
        return "Database error (" + code + "): " + ex.getMessage();
    }

    private static String firstNonBlank(String a, String b, String fallback) {
        if (a != null && !a.trim().isEmpty()) return a.trim();
        if (b != null && !b.trim().isEmpty()) return b.trim();
        return fallback;
    }

    private static String firstNonNull(String a, String b, String fallback) {
        if (a != null) return a;
        if (b != null) return b;
        return fallback;
    }

    public record ConnectionResult(boolean connected, String message) {}
}
