package aclc.ui;

import aclc.dao.GradesDAO;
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
import javax.swing.SwingWorker;
import javax.swing.table.DefaultTableModel;
import java.awt.BorderLayout;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.math.BigDecimal;
import java.sql.SQLException;
import java.util.List;

/**
 * Joined `grade_items` view with transactional Upsert + AVG() recomputation into `grades`.
 */
public class GradesPanel extends JPanel {

    private final GradesDAO gradesDao = new GradesDAO();
    private final StudentDAO studentDao = new StudentDAO();
    private final Runnable onDataChanged;

    private final JTextField txtSearch = new JTextField(16);
    private final DefaultTableModel model = new DefaultTableModel(
            new String[]{"Row ID", "Student ID", "Student Name", "Subject", "Component", "Item", "Score", "Max", "Subj Avg"}, 0
    ) {
        @Override
        public boolean isCellEditable(int row, int column) {
            return false;
        }
    };

    private final JComboBox<Student> cmbStudent = new JComboBox<>();
    private final JTextField txtSubject = new JTextField("Data Structures", 16);
    private final JComboBox<String> cmbComponent = new JComboBox<>(
            new String[]{"Written", "Projects", "Practical", "Exams"}
    );
    private final JTextField txtItem = new JTextField("Quiz 2", 16);
    private final JTextField txtScore = new JTextField("90", 8);
    private final JTextField txtMax = new JTextField("100", 8);

    public GradesPanel(Runnable onDataChanged) {
        this.onDataChanged = onDataChanged;
        setLayout(new BorderLayout(14, 14));
        setBackground(Theme.CANVAS);
        setBorder(BorderFactory.createEmptyBorder(18, 20, 18, 20));

        JPanel toolbar = Theme.cardPanel(10);
        toolbar.setLayout(new FlowLayout(FlowLayout.LEFT, 10, 4));
        JButton btnSearch = Theme.primaryButton("Filter Grades");
        toolbar.add(new JLabel("Search student / subject:"));
        toolbar.add(txtSearch);
        toolbar.add(btnSearch);
        add(toolbar, BorderLayout.NORTH);

        JPanel tableCard = Theme.cardPanel(12);
        tableCard.setLayout(new BorderLayout(0, 8));
        JLabel title = new JLabel("Grade Items (JOIN students + grades summary)");
        title.setFont(Theme.FONT_HEADING);
        title.setForeground(Theme.NAVY);
        JTable table = new JTable(model);
        Theme.styleTable(table);
        tableCard.add(title, BorderLayout.NORTH);
        tableCard.add(new JScrollPane(table), BorderLayout.CENTER);
        add(tableCard, BorderLayout.CENTER);

        // East score entry card
        JPanel formCard = Theme.cardPanel(16);
        formCard.setPreferredSize(new Dimension(320, 0));
        formCard.setLayout(new BorderLayout(0, 12));
        JLabel formTitle = new JLabel("Add / Update Score (Transaction)");
        formTitle.setFont(Theme.FONT_HEADING);
        formTitle.setForeground(Theme.NAVY);
        formCard.add(formTitle, BorderLayout.NORTH);

        JPanel fields = new JPanel(new GridBagLayout());
        fields.setBackground(Theme.CARD);
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(5, 4, 5, 4);
        g.fill = GridBagConstraints.HORIZONTAL;
        int r = 0;
        addField(fields, g, r++, "Student", cmbStudent);
        addField(fields, g, r++, "Subject *", txtSubject);
        addField(fields, g, r++, "Component", cmbComponent);
        addField(fields, g, r++, "Item Name *", txtItem);
        addField(fields, g, r++, "Score *", txtScore);
        addField(fields, g, r++, "Max Score *", txtMax);
        formCard.add(fields, BorderLayout.CENTER);

        JButton btnSave = Theme.primaryButton("Save Score & Recompute Avg");
        btnSave.addActionListener(e -> handleSaveScore());
        formCard.add(btnSave, BorderLayout.SOUTH);
        add(formCard, BorderLayout.EAST);

        btnSearch.addActionListener(e -> refreshData());
    }

    private void addField(JPanel panel, GridBagConstraints g, int row, String label, java.awt.Component comp) {
        g.gridx = 0;
        g.gridy = row;
        g.weightx = 0.0;
        JLabel lbl = new JLabel(label);
        lbl.setFont(Theme.FONT_BOLD);
        panel.add(lbl, g);
        g.gridx = 1;
        g.weightx = 1.0;
        panel.add(comp, g);
    }

    public void refreshData() {
        String search = txtSearch.getText();
        new SwingWorker<GradesSnapshot, Void>() {
            @Override
            protected GradesSnapshot doInBackground() throws Exception {
                return new GradesSnapshot(
                        studentDao.findAll("", "All Courses", "Student ID"),
                        gradesDao.findGradeItemsJoined(search)
                );
            }

            @Override
            protected void done() {
                try {
                    GradesSnapshot snap = get();
                    cmbStudent.removeAllItems();
                    for (Student s : snap.students) cmbStudent.addItem(s);
                    model.setRowCount(0);
                    for (Object[] row : snap.rows) model.addRow(row);
                } catch (Exception ex) {
                    JOptionPane.showMessageDialog(GradesPanel.this, ex.getMessage(), "Grades Error", JOptionPane.ERROR_MESSAGE);
                }
            }
        }.execute();
    }

    private void handleSaveScore() {
        Student stu = (Student) cmbStudent.getSelectedItem();
        if (stu == null) {
            JOptionPane.showMessageDialog(this, "No student selected.", "Validation", JOptionPane.WARNING_MESSAGE);
            return;
        }
        String subj = txtSubject.getText().trim();
        String item = txtItem.getText().trim();
        if (subj.isEmpty() || item.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Subject and Item Name are required.", "Validation", JOptionPane.WARNING_MESSAGE);
            return;
        }
        BigDecimal score;
        BigDecimal max;
        try {
            score = new BigDecimal(txtScore.getText().trim());
            max = new BigDecimal(txtMax.getText().trim());
        } catch (NumberFormatException ex) {
            JOptionPane.showMessageDialog(this, "Score and Max Score must be valid numbers.", "Validation", JOptionPane.WARNING_MESSAGE);
            return;
        }
        if (max.compareTo(BigDecimal.ZERO) <= 0 || score.compareTo(BigDecimal.ZERO) < 0 || score.compareTo(max) > 0) {
            JOptionPane.showMessageDialog(this, "Score must be between 0 and Max Score (Max > 0).", "Validation", JOptionPane.WARNING_MESSAGE);
            return;
        }

        try {
            gradesDao.upsertGradeItemAndRecompute(
                    stu.id(),
                    stu.courseShort() + " " + stu.yearLevel(),
                    subj,
                    String.valueOf(cmbComponent.getSelectedItem()),
                    item,
                    score,
                    max
            );
            JOptionPane.showMessageDialog(
                    this,
                    "Score saved and subject average recomputed atomically in MySQL!",
                    "Saved",
                    JOptionPane.INFORMATION_MESSAGE
            );
            refreshData();
            if (onDataChanged != null) onDataChanged.run();
        } catch (SQLException ex) {
            JOptionPane.showMessageDialog(this, Database.friendlySqlError(ex), "Database Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private record GradesSnapshot(List<Student> students, List<Object[]> rows) {}
}
