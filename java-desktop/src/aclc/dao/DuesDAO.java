package aclc.dao;

import aclc.db.Database;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Dues and Receipts DAO demonstrating explicit multi-step JDBC transactions:
 *   SELECT ... FOR UPDATE -> UPDATE dues_months -> INSERT INTO receipts -> COMMIT.
 * If either statement fails, ROLLBACK restores the database atomically.
 */
public class DuesDAO {

    public List<Object[]> findDuesJoined(String search) throws SQLException {
        StringBuilder sql = new StringBuilder(
                "SELECT d.id, s.student_id_no, s.full_name, d.month_full, d.amount, d.status, d.ref_no, d.paid_at " +
                "FROM dues_months d " +
                "JOIN students s ON s.id = d.student_id " +
                "WHERE 1=1"
        );
        boolean hasSearch = search != null && !search.trim().isEmpty();
        if (hasSearch) {
            sql.append(" AND (s.student_id_no LIKE ? OR s.full_name LIKE ? OR d.month_full LIKE ? OR d.status LIKE ?)");
        }
        sql.append(" ORDER BY s.student_id_no ASC, d.id ASC");

        List<Object[]> rows = new ArrayList<>();
        try (Connection conn = Database.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql.toString())) {
            if (hasSearch) {
                String like = "%" + search.trim() + "%";
                ps.setString(1, like);
                ps.setString(2, like);
                ps.setString(3, like);
                ps.setString(4, like);
            }
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    rows.add(new Object[]{
                            rs.getLong("id"),
                            rs.getString("student_id_no"),
                            rs.getString("full_name"),
                            rs.getString("month_full"),
                            rs.getBigDecimal("amount"),
                            rs.getString("status"),
                            rs.getString("ref_no"),
                            rs.getString("paid_at")
                    });
                }
            }
        }
        return rows;
    }

    public List<Object[]> findReceiptsJoined() throws SQLException {
        String sql = "SELECT r.ref_no, s.student_id_no, s.full_name, r.label, r.amount, r.channel, r.paid_at " +
                "FROM receipts r " +
                "JOIN students s ON s.id = r.student_id " +
                "ORDER BY r.paid_at DESC, r.id DESC";
        List<Object[]> rows = new ArrayList<>();
        try (Connection conn = Database.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) {
                rows.add(new Object[]{
                        rs.getString("ref_no"),
                        rs.getString("student_id_no"),
                        rs.getString("full_name"),
                        rs.getString("label"),
                        rs.getBigDecimal("amount"),
                        rs.getString("channel"),
                        String.valueOf(rs.getTimestamp("paid_at"))
                });
            }
        }
        return rows;
    }

    /**
     * Pays a due atomically inside a single JDBC transaction.
     * Locks the row with FOR UPDATE so it cannot be double-paid concurrently.
     */
    public String payDueTransaction(long duesMonthId, String channel) throws SQLException {
        String lockSql = "SELECT student_id, month_full, amount, status FROM dues_months WHERE id = ? FOR UPDATE";
        String updateSql = "UPDATE dues_months SET status = 'paid', ref_no = ?, paid_at = ? WHERE id = ?";
        String insertReceiptSql = "INSERT INTO receipts (student_id, dues_month_id, ref_no, label, amount, channel) VALUES (?, ?, ?, ?, ?, ?)";

        try (Connection conn = Database.getConnection()) {
            conn.setAutoCommit(false);
            try {
                long studentId;
                String monthFull;
                BigDecimal amount;
                String currentStatus;

                try (PreparedStatement psLock = conn.prepareStatement(lockSql)) {
                    psLock.setLong(1, duesMonthId);
                    try (ResultSet rs = psLock.executeQuery()) {
                        if (!rs.next()) {
                            throw new SQLException("Selected dues record no longer exists.");
                        }
                        studentId = rs.getLong("student_id");
                        monthFull = rs.getString("month_full");
                        amount = rs.getBigDecimal("amount");
                        currentStatus = rs.getString("status");
                    }
                }

                if ("paid".equalsIgnoreCase(currentStatus)) {
                    throw new SQLException("This month is already marked as paid.");
                }

                String prefix = "GCash".equalsIgnoreCase(channel) ? "GC-" : "CSH-";
                String refNo = prefix + LocalDate.now().getYear() + "-" + UUID.randomUUID().toString().substring(0, 6).toUpperCase();
                String paidDate = LocalDate.now().toString();

                try (PreparedStatement psUpd = conn.prepareStatement(updateSql)) {
                    psUpd.setString(1, refNo);
                    psUpd.setString(2, paidDate);
                    psUpd.setLong(3, duesMonthId);
                    psUpd.executeUpdate();
                }

                try (PreparedStatement psRec = conn.prepareStatement(insertReceiptSql)) {
                    psRec.setLong(1, studentId);
                    psRec.setLong(2, duesMonthId);
                    psRec.setString(3, refNo);
                    psRec.setString(4, monthFull + " Council Due");
                    psRec.setBigDecimal(5, amount);
                    psRec.setString(6, channel);
                    psRec.executeUpdate();
                }

                conn.commit();
                return refNo;
            } catch (SQLException ex) {
                conn.rollback();
                throw ex;
            } finally {
                conn.setAutoCommit(true);
            }
        }
    }
}
