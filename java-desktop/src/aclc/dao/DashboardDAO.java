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
 * Provides aggregate dashboard metrics (COUNT, AVG, SUM, GROUP BY)
 * and multi-table JOIN summary rows for the Dashboard screen.
 */
public class DashboardDAO {

    public Metrics getMetrics() throws SQLException {
        int totalStudents = 0;
        double avgGrade = 0.0;
        BigDecimal totalCollected = BigDecimal.ZERO;
        int missingReqs = 0;

        try (Connection conn = Database.getConnection()) {
            try (PreparedStatement ps = conn.prepareStatement("SELECT COUNT(*) AS c FROM students");
                 ResultSet rs = ps.executeQuery()) {
                if (rs.next()) totalStudents = rs.getInt("c");
            }
            try (PreparedStatement ps = conn.prepareStatement("SELECT COALESCE(AVG(score), 0) AS avg_sc FROM grades");
                 ResultSet rs = ps.executeQuery()) {
                if (rs.next()) avgGrade = rs.getDouble("avg_sc");
            }
            try (PreparedStatement ps = conn.prepareStatement("SELECT COALESCE(SUM(amount), 0) AS total_paid FROM receipts");
                 ResultSet rs = ps.executeQuery()) {
                if (rs.next()) totalCollected = rs.getBigDecimal("total_paid");
            }
            try (PreparedStatement ps = conn.prepareStatement(
                    "SELECT COUNT(*) AS miss_cnt FROM requirements WHERE status = 'missing'");
                 ResultSet rs = ps.executeQuery()) {
                if (rs.next()) missingReqs = rs.getInt("miss_cnt");
            }
        }
        return new Metrics(totalStudents, avgGrade, totalCollected, missingReqs);
    }

    /**
     * Multi-table JOIN with GROUP BY aggregate reporting per student.
     */
    public List<Object[]> findStudentSummaryJoined() throws SQLException {
        String sql = "SELECT s.student_id_no, s.full_name, s.course_short, s.year_level, " +
                "COALESCE(ROUND(AVG(g.score), 1), 0) AS avg_grade, " +
                "COUNT(DISTINCT CASE WHEN r.status = 'missing' THEN r.id END) AS missing_reqs, " +
                "COALESCE((SELECT SUM(rc.amount) FROM receipts rc WHERE rc.student_id = s.id), 0) AS paid_total " +
                "FROM students s " +
                "LEFT JOIN grades g ON g.student_id = s.id " +
                "LEFT JOIN requirements r ON r.student_id = s.id " +
                "GROUP BY s.id, s.student_id_no, s.full_name, s.course_short, s.year_level " +
                "ORDER BY s.student_id_no ASC";

        List<Object[]> rows = new ArrayList<>();
        try (Connection conn = Database.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            while (rs.next()) {
                rows.add(new Object[]{
                        rs.getString("student_id_no"),
                        rs.getString("full_name"),
                        rs.getString("course_short"),
                        rs.getString("year_level"),
                        rs.getDouble("avg_grade"),
                        rs.getInt("missing_reqs"),
                        "PHP " + rs.getBigDecimal("paid_total").toPlainString()
                });
            }
        }
        return rows;
    }

    public record Metrics(int totalStudents, double avgGrade, BigDecimal duesCollected, int missingRequirements) {}
}
