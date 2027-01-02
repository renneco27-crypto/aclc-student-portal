package aclc.dao;

import aclc.db.Database;

import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/**
 * Manages atomic `grade_items` rows and transactionally recomputes the
 * denormalized `grades` per-subject average summary table.
 */
public class GradesDAO {

    public List<Object[]> findGradeItemsJoined(String search) throws SQLException {
        StringBuilder sql = new StringBuilder(
                "SELECT gi.id, s.student_id_no, s.full_name, gi.subject, gi.component, " +
                "gi.item_name, gi.score, gi.max_score, COALESCE(g.score, 0) AS subject_avg " +
                "FROM grade_items gi " +
                "JOIN students s ON s.id = gi.student_id " +
                "LEFT JOIN grades g ON g.student_id = gi.student_id AND g.subject = gi.subject " +
                "WHERE 1=1"
        );
        boolean hasSearch = search != null && !search.trim().isEmpty();
        if (hasSearch) {
            sql.append(" AND (s.student_id_no LIKE ? OR s.full_name LIKE ? OR gi.subject LIKE ? OR gi.item_name LIKE ?)");
        }
        sql.append(" ORDER BY s.student_id_no ASC, gi.subject ASC, gi.component ASC, gi.item_name ASC");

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
                            rs.getString("subject"),
                            rs.getString("component"),
                            rs.getString("item_name"),
                            rs.getBigDecimal("score"),
                            rs.getBigDecimal("max_score"),
                            rs.getInt("subject_avg")
                    });
                }
            }
        }
        return rows;
    }

    /**
     * Explicit JDBC Transaction:
     *   1. Upserts the score in `grade_items`
     *   2. Recomputes the rounded subject average using SQL AVG() GROUP BY
     *   3. Upserts the summary score into `grades`
     *   Rolls back both steps if any SQL error occurs.
     */
    public void upsertGradeItemAndRecompute(
            long studentId,
            String section,
            String subject,
            String component,
            String itemName,
            BigDecimal score,
            BigDecimal maxScore
    ) throws SQLException {
        String upsertItem = "INSERT INTO grade_items (student_id, section, subject, component, item_name, score, max_score) " +
                "VALUES (?, ?, ?, ?, ?, ?, ?) " +
                "ON DUPLICATE KEY UPDATE score = VALUES(score), max_score = VALUES(max_score), section = VALUES(section)";

        String computeAvg = "SELECT LEAST(100, GREATEST(50, ROUND(AVG((score / max_score) * 100)))) AS avg_sc " +
                "FROM grade_items WHERE student_id = ? AND subject = ? GROUP BY student_id, subject";

        String upsertSummary = "INSERT INTO grades (student_id, subject, score) VALUES (?, ?, ?) " +
                "ON DUPLICATE KEY UPDATE score = VALUES(score)";

        try (Connection conn = Database.getConnection()) {
            conn.setAutoCommit(false);
            try {
                try (PreparedStatement ps = conn.prepareStatement(upsertItem)) {
                    ps.setLong(1, studentId);
                    ps.setString(2, section);
                    ps.setString(3, subject);
                    ps.setString(4, component);
                    ps.setString(5, itemName);
                    ps.setBigDecimal(6, score);
                    ps.setBigDecimal(7, maxScore);
                    ps.executeUpdate();
                }

                int newAvg = 75;
                try (PreparedStatement psAvg = conn.prepareStatement(computeAvg)) {
                    psAvg.setLong(1, studentId);
                    psAvg.setString(2, subject);
                    try (ResultSet rs = psAvg.executeQuery()) {
                        if (rs.next()) newAvg = rs.getInt("avg_sc");
                    }
                }

                try (PreparedStatement psSum = conn.prepareStatement(upsertSummary)) {
                    psSum.setLong(1, studentId);
                    psSum.setString(2, subject);
                    psSum.setInt(3, newAvg);
                    psSum.executeUpdate();
                }

                conn.commit();
            } catch (SQLException ex) {
                conn.rollback();
                throw ex;
            } finally {
                conn.setAutoCommit(true);
            }
        }
    }
}
