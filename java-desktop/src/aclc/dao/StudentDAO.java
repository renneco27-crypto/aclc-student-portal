package aclc.dao;

import aclc.db.Database;
import aclc.model.Student;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

/**
 * Full CRUD + parameterized search/filter/sort for `students`.
 * Creating a student uses an explicit JDBC transaction so the student row,
 * all 5 standard requirements, and initial monthly dues are created atomically.
 */
public class StudentDAO {

    private static final String[] DEFAULT_REQUIREMENTS = {
            "Form 138",
            "Good Moral",
            "Birth Certificate",
            "2x2 Photo",
            "Medical Certificate"
    };

    private static final String[][] DEFAULT_DUES = {
            {"Oct", "OCTOBER 2026", "50.00", "due"},
            {"Nov", "NOVEMBER 2026", "50.00", "upcoming"},
            {"Dec", "DECEMBER 2026", "50.00", "upcoming"},
            {"Jan", "JANUARY 2027", "50.00", "upcoming"}
    };

    public List<Student> findAll(String search, String courseFilter, String sortBy) throws SQLException {
        StringBuilder sql = new StringBuilder(
                "SELECT id, student_id_no, first_name, full_name, course, course_short, " +
                "year_level, email, phone, address, guardian, enrollment_status " +
                "FROM students WHERE 1=1"
        );
        List<String> params = new ArrayList<>();

        if (search != null && !search.trim().isEmpty()) {
            sql.append(" AND (student_id_no LIKE ? OR full_name LIKE ? OR email LIKE ? OR course_short LIKE ?)");
            String like = "%" + search.trim() + "%";
            params.add(like);
            params.add(like);
            params.add(like);
            params.add(like);
        }
        if (courseFilter != null && !courseFilter.equals("All Courses")) {
            sql.append(" AND course_short = ?");
            params.add(courseFilter);
        }

        // Allow-list sorting to prevent SQL injection in ORDER BY clause
        String orderClause = switch (sortBy == null ? "" : sortBy) {
            case "Name (A-Z)" -> " ORDER BY full_name ASC";
            case "Name (Z-A)" -> " ORDER BY full_name DESC";
            case "Course" -> " ORDER BY course_short ASC, full_name ASC";
            case "Year Level" -> " ORDER BY year_level ASC, full_name ASC";
            default -> " ORDER BY student_id_no ASC";
        };
        sql.append(orderClause);

        List<Student> list = new ArrayList<>();
        try (Connection conn = Database.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql.toString())) {
            for (int i = 0; i < params.size(); i++) {
                ps.setString(i + 1, params.get(i));
            }
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    list.add(mapRow(rs));
                }
            }
        }
        return list;
    }

    /**
     * Explicit JDBC Transaction:
     *   Inserts student + 5 requirements + 4 monthly dues rows.
     *   If any step fails, ALL changes roll back so no half-created student exists.
     */
    public long create(Student s) throws SQLException {
        String insertStu = "INSERT INTO students " +
                "(student_id_no, first_name, full_name, course, course_short, year_level, email, phone, address, guardian, enrollment_status) " +
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        String insertReq = "INSERT INTO requirements (student_id, name, status, note) VALUES (?, ?, 'missing', 'Required for enrollment')";
        String insertDue = "INSERT INTO dues_months (student_id, month_key, month_full, amount, status) VALUES (?, ?, ?, ?, ?)";

        try (Connection conn = Database.getConnection()) {
            conn.setAutoCommit(false);
            try (PreparedStatement psStu = conn.prepareStatement(insertStu, Statement.RETURN_GENERATED_KEYS)) {
                psStu.setString(1, s.studentIdNo());
                psStu.setString(2, s.firstName());
                psStu.setString(3, s.fullName());
                psStu.setString(4, s.course());
                psStu.setString(5, s.courseShort());
                psStu.setString(6, s.yearLevel());
                psStu.setString(7, s.email());
                psStu.setString(8, s.phone());
                psStu.setString(9, s.address());
                psStu.setString(10, s.guardian());
                psStu.setString(11, s.enrollmentStatus());
                psStu.executeUpdate();

                long newId;
                try (ResultSet keys = psStu.getGeneratedKeys()) {
                    if (!keys.next()) {
                        throw new SQLException("Failed to retrieve generated student ID.");
                    }
                    newId = keys.getLong(1);
                }

                try (PreparedStatement psReq = conn.prepareStatement(insertReq)) {
                    for (String reqName : DEFAULT_REQUIREMENTS) {
                        psReq.setLong(1, newId);
                        psReq.setString(2, reqName);
                        psReq.addBatch();
                    }
                    psReq.executeBatch();
                }

                try (PreparedStatement psDue = conn.prepareStatement(insertDue)) {
                    for (String[] due : DEFAULT_DUES) {
                        psDue.setLong(1, newId);
                        psDue.setString(2, due[0]);
                        psDue.setString(3, due[1]);
                        psDue.setBigDecimal(4, new java.math.BigDecimal(due[2]));
                        psDue.setString(5, due[3]);
                        psDue.addBatch();
                    }
                    psDue.executeBatch();
                }

                conn.commit();
                return newId;
            } catch (SQLException ex) {
                conn.rollback();
                throw ex;
            } finally {
                conn.setAutoCommit(true);
            }
        }
    }

    public void update(Student s) throws SQLException {
        String sql = "UPDATE students SET student_id_no = ?, first_name = ?, full_name = ?, " +
                "course = ?, course_short = ?, year_level = ?, email = ?, phone = ?, " +
                "address = ?, guardian = ?, enrollment_status = ? WHERE id = ?";
        try (Connection conn = Database.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setString(1, s.studentIdNo());
            ps.setString(2, s.firstName());
            ps.setString(3, s.fullName());
            ps.setString(4, s.course());
            ps.setString(5, s.courseShort());
            ps.setString(6, s.yearLevel());
            ps.setString(7, s.email());
            ps.setString(8, s.phone());
            ps.setString(9, s.address());
            ps.setString(10, s.guardian());
            ps.setString(11, s.enrollmentStatus());
            ps.setLong(12, s.id());
            ps.executeUpdate();
        }
    }

    public void delete(long id) throws SQLException {
        String sql = "DELETE FROM students WHERE id = ?";
        try (Connection conn = Database.getConnection();
             PreparedStatement ps = conn.prepareStatement(sql)) {
            ps.setLong(1, id);
            ps.executeUpdate();
        }
    }

    private Student mapRow(ResultSet rs) throws SQLException {
        return new Student(
                rs.getLong("id"),
                rs.getString("student_id_no"),
                rs.getString("first_name"),
                rs.getString("full_name"),
                rs.getString("course"),
                rs.getString("course_short"),
                rs.getString("year_level"),
                rs.getString("email"),
                rs.getString("phone"),
                rs.getString("address"),
                rs.getString("guardian"),
                rs.getString("enrollment_status")
        );
    }
}
