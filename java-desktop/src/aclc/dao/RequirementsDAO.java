package aclc.dao;

import aclc.db.Database;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/**
 * Multi-table JOIN listing and status updates for the 5 standard student requirements.
 */
public class RequirementsDAO {

    public List<Object[]> findRequirementsJoined(String search) throws SQLException {
        StringBuilder sql = new StringBuilder(
                "SELECT r.id, s.student_id_no, s.full_name, r.name, r.status, r.note, r.updated_at " +
                "FROM requirements r " +
                "JOIN students s ON s.id = r.student_id " +
                "WHERE 1=1"
        );
        boolean hasSearch = search != null && !search.trim().isEmpty();
        if (hasSearch) {
            sql.append(" AND (s.student_id_no LIKE ? OR s.full_name LIKE ? OR r.name LIKE ? OR r.status LIKE ?)");
        }
        sql.append(" ORDER BY s.student_id_no ASC, r.id ASC");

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
                            rs.getString("name"),
                            rs.getString("status"),
                            rs.getString("note"),
                            String.valueOf(rs.getTimestamp("updated_at"))
                    });
                }
            }
        }
        return rows;
    }

    public void updateStatus(long requirementId, String newStatus, String note) throws SQLException {
        String sql = "UPDATE requirements SET status = ?, note = ? WHERE id = ?";
        try (Connection conn = Database.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, newStatus);
            ps.setString(2, note);
            ps.setLong(3, requirementId);
            ps.executeUpdate();
        }
    }
}
