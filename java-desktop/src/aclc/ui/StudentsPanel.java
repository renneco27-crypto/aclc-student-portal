package aclc.ui;

import aclc.dao.StudentDAO;
import aclc.db.Database;
import aclc.model.Student;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.ListSelectionModel;
import javax.swing.SwingWorker;
import javax.swing.table.DefaultTableModel;
import java.awt.BorderLayout;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/**
 * Full CRUD screen for `students` using DefaultTableModel, GridBagLayout form,
 * parameterized search/filter/sort, Swing validation, and JOptionPane prompts.
 */
public class StudentsPanel extends JPanel {

    private final StudentDAO dao = new StudentDAO();
    private final Runnable onDataChanged;
    private List<Student> currentStudents = new ArrayList<>();
    private long selectedDbId = -1;

    private final JTextField txtSearch = new JTextField(16);
    private final JComboBox<String> cmbFilterCourse = new JComboBox<>(
            new String[]{"All Courses", "BSIT", "BSCS", "BSHM", "BSTM", "BSCRIM"}
    );
    private final JComboBox<String> cmbSort = new JComboBox<>(
            new String[]{"Student ID", "Name (A-Z)", "Name (Z-A)", "Course", "Year Level"}
    );

    private final DefaultTableModel model = new DefaultTableModel(
            new String[]{"Student ID", "Full Name", "Course", "Year", "Email", "Guardian", "Status"}, 0
    ) {
        @Override
        public boolean isCellEditable(int row, int column) {
            return false;
        }
    };
    private final JTable table = new JTable(model);

    // Form fields
    private final JTextField txtIdNo = new JTextField(18);
    private final JTextField txtFullName = new JTextField(18);
    private final JComboBox<String> cmbCourse = new JComboBox<>(new String[]{
            "BS Information Technology",
            "BS Computer Science",
            "BS Hospitality Management",
            "BS Tourism Management",
            "BS Criminology"
    });
    private final JComboBox<String> cmbYear = new JComboBox<>(
            new String[]{"1st Year", "2nd Year", "3rd Year", "4th Year"}
    );
    private final JTextField txtEmail = new JTextField(18);
    private final JTextField txtPhone = new JTextField(18);
    private final JTextField txtAddress = new JTextField(18);
    private final JTextField txtGuardian = new JTextField(18);
    private final JComboBox<String> cmbStatus = new JComboBox<>(
            new String[]{"enrolled", "applicant", "requirements_approved"}
    );

    public StudentsPanel(Runnable onDataChanged) {
        this.onDataChanged = onDataChanged;
        setLayout(new BorderLayout(14, 14));
        setBackground(Theme.CANVAS);
        setBorder(BorderFactory.createEmptyBorder(18, 20, 18, 20));

        // Top search/filter/sort bar
        JPanel toolbar = Theme.cardPanel(10);
        toolbar.setLayout(new FlowLayout(FlowLayout.LEFT, 10, 4));
        JButton btnSearch = Theme.primaryButton("Search / Filter");
        JButton btnReset = Theme.secondaryButton("Reset");
        toolbar.add(new JLabel("Search:"));
        toolbar.add(txtSearch);
        toolbar.add(new JLabel("Course:"));
        toolbar.add(cmbFilterCourse);
        toolbar.add(new JLabel("Sort:"));
        toolbar.add(cmbSort);
        toolbar.add(btnSearch);
        toolbar.add(btnReset);
        add(toolbar, BorderLayout.NORTH);

        // Center table card
        JPanel tableCard = Theme.cardPanel(12);
        tableCard.setLayout(new BorderLayout(0, 8));
        JLabel tblTitle = new JLabel("Registered Students (Select a row to Edit or Delete)");
        tblTitle.setFont(Theme.FONT_HEADING);
        tblTitle.setForeground(Theme.NAVY);
        Theme.styleTable(table);
        table.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        table.getSelectionModel().addListSelectionListener(e -> {
            if (!e.getValueIsAdjusting()) loadSelectedRowIntoForm();
        });
        tableCard.add(tblTitle, BorderLayout.NORTH);
        tableCard.add(new JScrollPane(table), BorderLayout.CENTER);
        add(tableCard, BorderLayout.CENTER);

        // East GridBagLayout CRUD Form
        JPanel formCard = Theme.cardPanel(16);
        formCard.setPreferredSize(new Dimension(330, 0));
        formCard.setLayout(new BorderLayout(0, 12));
        JLabel formTitle = new JLabel("Student Record Form");
        formTitle.setFont(Theme.FONT_HEADING);
        formTitle.setForeground(Theme.NAVY);
        formCard.add(formTitle, BorderLayout.NORTH);

        JPanel fields = new JPanel(new GridBagLayout());
        fields.setBackground(Theme.CARD);
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(4, 4, 4, 4);
        g.fill = GridBagConstraints.HORIZONTAL;
        g.anchor = GridBagConstraints.WEST;

        int row = 0;
        addField(fields, g, row++, "Student ID *", txtIdNo);
        addField(fields, g, row++, "Full Name *", txtFullName);
        addField(fields, g, row++, "Course", cmbCourse);
        addField(fields, g, row++, "Year Level", cmbYear);
        addField(fields, g, row++, "Email *", txtEmail);
        addField(fields, g, row++, "Phone", txtPhone);
        addField(fields, g, row++, "Address", txtAddress);
        addField(fields, g, row++, "Guardian", txtGuardian);
        addField(fields, g, row++, "Status", cmbStatus);
        formCard.add(new JScrollPane(fields), BorderLayout.CENTER);

        JPanel btnRow = new JPanel(new FlowLayout(FlowLayout.CENTER, 6, 4));
        btnRow.setBackground(Theme.CARD);
        JButton btnAdd = Theme.primaryButton("Add");
        JButton btnUpdate = Theme.secondaryButton("Update");
        JButton btnDelete = Theme.dangerButton("Delete");
        JButton btnClear = Theme.secondaryButton("Clear");
        btnRow.add(btnAdd);
        btnRow.add(btnUpdate);
        btnRow.add(btnDelete);
        btnRow.add(btnClear);
        formCard.add(btnRow, BorderLayout.SOUTH);
        add(formCard, BorderLayout.EAST);

        // Listeners
        btnSearch.addActionListener(e -> refreshData());
        btnReset.addActionListener(e -> {
            txtSearch.setText("");
            cmbFilterCourse.setSelectedIndex(0);
            cmbSort.setSelectedIndex(0);
            refreshData();
        });
        btnAdd.addActionListener(e -> handleCreate());
        btnUpdate.addActionListener(e -> handleUpdate());
        btnDelete.addActionListener(e -> handleDelete());
        btnClear.addActionListener(e -> clearForm());
    }

    private void addField(JPanel panel, GridBagConstraints g, int row, String label, java.awt.Component comp) {
        g.gridx = 0;
        g.gridy = row;
        g.weightx = 0.0;
        JLabel lbl = new JLabel(label);
        lbl.setFont(Theme.FONT_BOLD);
        lbl.setForeground(Theme.TEXT);
        panel.add(lbl, g);

        g.gridx = 1;
        g.weightx = 1.0;
        panel.add(comp, g);
    }

    public void refreshData() {
        String search = txtSearch.getText();
        String course = String.valueOf(cmbFilterCourse.getSelectedItem());
        String sort = String.valueOf(cmbSort.getSelectedItem());

        new SwingWorker<List<Student>, Void>() {
            @Override
            protected List<Student> doInBackground() throws Exception {
                return dao.findAll(search, course, sort);
            }

            @Override
            protected void done() {
                try {
                    currentStudents = get();
                    model.setRowCount(0);
                    for (Student s : currentStudents) {
                        model.addRow(new Object[]{
                                s.studentIdNo(), s.fullName(), s.courseShort(),
                                s.yearLevel(), s.email(), s.guardian(), s.enrollmentStatus()
                        });
                    }
                } catch (Exception ex) {
                    Throwable cause = ex.getCause() != null ? ex.getCause() : ex;
                    if (cause instanceof SQLException sqlEx) {
                        showError(Database.friendlySqlError(sqlEx));
                    } else {
                        showError(cause.getMessage());
                    }
                }
            }
        }.execute();
    }

    private void loadSelectedRowIntoForm() {
        int viewRow = table.getSelectedRow();
        if (viewRow < 0 || viewRow >= currentStudents.size()) return;
        Student s = currentStudents.get(viewRow);
        selectedDbId = s.id();
        txtIdNo.setText(s.studentIdNo());
        txtFullName.setText(s.fullName());
        cmbCourse.setSelectedItem(s.course());
        cmbYear.setSelectedItem(s.yearLevel());
        txtEmail.setText(s.email());
        txtPhone.setText(s.phone());
        txtAddress.setText(s.address());
        txtGuardian.setText(s.guardian());
        cmbStatus.setSelectedItem(s.enrollmentStatus());
    }

    private Student validateAndBuild(long id) {
        String idNo = txtIdNo.getText().trim();
        String full = txtFullName.getText().trim();
        String email = txtEmail.getText().trim().toLowerCase();
        if (idNo.isEmpty() || full.isEmpty() || email.isEmpty()) {
            showError("Student ID, Full Name, and Email are required.");
            return null;
        }
        if (full.length() < 3) {
            showError("Full Name must be at least 3 characters.");
            return null;
        }
        if (!email.contains("@") || !email.contains(".")) {
            showError("Please enter a valid email address (example: name@aclc.edu.ph).");
            return null;
        }
        String course = String.valueOf(cmbCourse.getSelectedItem());
        String phone = txtPhone.getText().trim().isEmpty() ? "+63 912 000 0000" : txtPhone.getText().trim();
        String addr = txtAddress.getText().trim().isEmpty() ? "Ormoc City" : txtAddress.getText().trim();
        String guardian = txtGuardian.getText().trim().isEmpty() ? "Parent / Guardian" : txtGuardian.getText().trim();
        return new Student(
                id,
                idNo,
                Student.extractFirstName(full),
                full,
                course,
                Student.toCourseShort(course),
                String.valueOf(cmbYear.getSelectedItem()),
                email,
                phone,
                addr,
                guardian,
                String.valueOf(cmbStatus.getSelectedItem())
        );
    }

    private void handleCreate() {
        Student s = validateAndBuild(0);
        if (s == null) return;
        try {
            dao.create(s);
            JOptionPane.showMessageDialog(
                    this,
                    "Added student " + s.fullName() + " (" + s.studentIdNo() + ") with 5 requirements & dues.",
                    "Student Created",
                    JOptionPane.INFORMATION_MESSAGE
            );
            clearForm();
            refreshData();
            if (onDataChanged != null) onDataChanged.run();
        } catch (SQLException ex) {
            showError(Database.friendlySqlError(ex));
        }
    }

    private void handleUpdate() {
        if (selectedDbId < 0) {
            showError("Select a student row from the table first before updating.");
            return;
        }
        Student s = validateAndBuild(selectedDbId);
        if (s == null) return;
        try {
            dao.update(s);
            JOptionPane.showMessageDialog(
                    this,
                    "Updated student record for " + s.fullName() + ".",
                    "Student Updated",
                    JOptionPane.INFORMATION_MESSAGE
            );
            refreshData();
            if (onDataChanged != null) onDataChanged.run();
        } catch (SQLException ex) {
            showError(Database.friendlySqlError(ex));
        }
    }

    private void handleDelete() {
        if (selectedDbId < 0) {
            showError("Select a student row from the table first before deleting.");
            return;
        }
        int confirm = JOptionPane.showConfirmDialog(
                this,
                "Delete " + txtFullName.getText().trim() + " (" + txtIdNo.getText().trim() + ")?\n" +
                "All linked grades, requirements, dues, and receipts will also be removed (ON DELETE CASCADE).",
                "Confirm Delete",
                JOptionPane.YES_NO_OPTION,
                JOptionPane.WARNING_MESSAGE
        );
        if (confirm != JOptionPane.YES_OPTION) return;
        try {
            dao.delete(selectedDbId);
            JOptionPane.showMessageDialog(this, "Student deleted.", "Deleted", JOptionPane.INFORMATION_MESSAGE);
            clearForm();
            refreshData();
            if (onDataChanged != null) onDataChanged.run();
        } catch (SQLException ex) {
            showError(Database.friendlySqlError(ex));
        }
    }

    private void clearForm() {
        selectedDbId = -1;
        table.clearSelection();
        txtIdNo.setText("");
        txtFullName.setText("");
        txtEmail.setText("");
        txtPhone.setText("");
        txtAddress.setText("Ormoc City");
        txtGuardian.setText("");
        cmbCourse.setSelectedIndex(0);
        cmbYear.setSelectedIndex(0);
        cmbStatus.setSelectedIndex(0);
    }

    private void showError(String msg) {
        JOptionPane.showMessageDialog(this, msg, "Validation / Database Error", JOptionPane.ERROR_MESSAGE);
    }
}
