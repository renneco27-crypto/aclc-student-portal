package aclc.ui;

import aclc.dao.RequirementsDAO;
import aclc.db.Database;

import javax.swing.BorderFactory;
import javax.swing.JButton;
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
import java.awt.FlowLayout;
import java.sql.SQLException;
import java.util.List;

/**
 * Manages the 5 standard enrollment requirements per student (Form 138,
 * Good Moral, Birth Certificate, 2x2 Photo, Medical Certificate).
 */
public class RequirementsPanel extends JPanel {

    private final RequirementsDAO dao = new RequirementsDAO();
    private final Runnable onDataChanged;

    private final JTextField txtSearch = new JTextField(18);
    private final DefaultTableModel model = new DefaultTableModel(
            new String[]{"Req ID", "Student ID", "Student Name", "Document", "Status", "Note", "Updated"}, 0
    ) {
        @Override
        public boolean isCellEditable(int row, int column) {
            return false;
        }
    };
    private final JTable table = new JTable(model);

    public RequirementsPanel(Runnable onDataChanged) {
        this.onDataChanged = onDataChanged;
        setLayout(new BorderLayout(0, 14));
        setBackground(Theme.CANVAS);
        setBorder(BorderFactory.createEmptyBorder(18, 20, 18, 20));

        JPanel toolbar = Theme.cardPanel(10);
        toolbar.setLayout(new FlowLayout(FlowLayout.LEFT, 10, 4));
        JButton btnFilter = Theme.primaryButton("Filter");
        toolbar.add(new JLabel("Search student / document / status:"));
        toolbar.add(txtSearch);
        toolbar.add(btnFilter);
        add(toolbar, BorderLayout.NORTH);

        JPanel tableCard = Theme.cardPanel(12);
        tableCard.setLayout(new BorderLayout(0, 10));
        JLabel title = new JLabel("Student Requirements Checklist (5 Standard Documents)");
        title.setFont(Theme.FONT_HEADING);
        title.setForeground(Theme.NAVY);
        Theme.styleTable(table);
        table.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);
        tableCard.add(title, BorderLayout.NORTH);
        tableCard.add(new JScrollPane(table), BorderLayout.CENTER);
        add(tableCard, BorderLayout.CENTER);

        JPanel actions = Theme.cardPanel(10);
        actions.setLayout(new FlowLayout(FlowLayout.RIGHT, 10, 4));
        JButton btnApprove = Theme.primaryButton("Approve Selected");
        JButton btnSubmitted = Theme.secondaryButton("Mark Submitted");
        JButton btnMissing = Theme.secondaryButton("Mark Missing");
        JButton btnDecline = Theme.dangerButton("Decline");
        actions.add(btnApprove);
        actions.add(btnSubmitted);
        actions.add(btnMissing);
        actions.add(btnDecline);
        add(actions, BorderLayout.SOUTH);

        btnFilter.addActionListener(e -> refreshData());
        btnApprove.addActionListener(e -> applyStatus("approved", "Verified by Registrar"));
        btnSubmitted.addActionListener(e -> applyStatus("submitted", "Submitted for review"));
        btnMissing.addActionListener(e -> applyStatus("missing", "Pending submission"));
        btnDecline.addActionListener(e -> applyStatus("declined", "Declined — please re-submit"));
    }

    public void refreshData() {
        String search = txtSearch.getText();
        new SwingWorker<List<Object[]>, Void>() {
            @Override
            protected List<Object[]> doInBackground() throws Exception {
                return dao.findRequirementsJoined(search);
            }

            @Override
            protected void done() {
                try {
                    model.setRowCount(0);
                    for (Object[] row : get()) model.addRow(row);
                } catch (Exception ex) {
                    JOptionPane.showMessageDialog(RequirementsPanel.this, ex.getMessage(), "Requirements Error", JOptionPane.ERROR_MESSAGE);
                }
            }
        }.execute();
    }

    private void applyStatus(String status, String note) {
        int r = table.getSelectedRow();
        if (r < 0) {
            JOptionPane.showMessageDialog(this, "Select a requirement row first.", "No Selection", JOptionPane.WARNING_MESSAGE);
            return;
        }
        long reqId = Long.parseLong(String.valueOf(model.getValueAt(r, 0)));
        try {
            dao.updateStatus(reqId, status, note);
            refreshData();
            if (onDataChanged != null) onDataChanged.run();
        } catch (SQLException ex) {
            JOptionPane.showMessageDialog(this, Database.friendlySqlError(ex), "Database Error", JOptionPane.ERROR_MESSAGE);
        }
    }
}
