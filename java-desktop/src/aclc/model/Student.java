package aclc.model;

/**
 * Immutable data model representing one row in the `students` MySQL table.
 */
public record Student(
        long id,
        String studentIdNo,
        String firstName,
        String fullName,
        String course,
        String courseShort,
        String yearLevel,
        String email,
        String phone,
        String address,
        String guardian,
        String enrollmentStatus
) {
    public static String toCourseShort(String courseName) {
        if (courseName == null) return "BSIT";
        String low = courseName.toLowerCase();
        if (low.contains("computer science")) return "BSCS";
        if (low.contains("hospitality")) return "BSHM";
        if (low.contains("tourism")) return "BSTM";
        if (low.contains("criminology")) return "BSCRIM";
        return "BSIT";
    }

    public static String extractFirstName(String fullName) {
        if (fullName == null) return "Student";
        String trimmed = fullName.trim();
        int sp = trimmed.indexOf(' ');
        return sp > 0 ? trimmed.substring(0, sp) : trimmed;
    }

    @Override
    public String toString() {
        return studentIdNo + " - " + fullName;
    }
}
