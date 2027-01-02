package aclc.ui;

import aclc.dao.DashboardDAO;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.SwingWorker;
import javax.swing.table.DefaultTableModel;
import java.awt.BorderLayout;
import java.awt.GridLayout;
import java.util.List;

/**
 * Dashboard view displaying SQL aggregate KPI cards (COUNT, AVG, SUM)
 * and a multi-table JOIN summary table grouped by student.
 */
public class DashboardPanel extends JPanel {

    private final DashboardDAO dao = new DashboardDAO();

    private final JLabel lblStudents = new JLabel("0");
    private final JLabel lblAvgGrade = new JLabel("0.0");
    private final JLabel lblDuesPaid = new JLabel("PHP 0.00");
    private final JLabel lblMissingReqs = new JLabel("0");

    private final DefaultTableModel model = new DefaultTableModel(
            new String[]{"Student ID", "Full Name", "Course", "Year", "Avg Grade", "Missing Reqs", "Total Paid"}, 0
    ) {
        @Override
        public boolean isCellEditable(int row, int column) {
            return false;
        }
    };

    public DashboardPanel() {
        setLayout(new BorderLayout(0, 16));
        setBackground(Theme.CANVAS);
        setBorder(BorderFactory.createEmptyBorder(18, 20, 18, 20));

        // Top KPI cards row
        JPanel kpiGrid = new JPanel(new GridLayout(1, 4, 14, 0));
        kpiGrid.setBackground(Theme.CANVAS);
        kpiGrid.add(buildKpiCard("Total Students (COUNT)", lblStudents, Theme.BLUE));
        kpiGrid.add(buildKpiCard("Overall Average (AVG)", lblAvgGrade, Theme.GREEN));
        kpiGrid.add(buildKpiCard("Dues Collected (SUM)", lblDuesPaid, Theme.NAVY));
        kpiGrid.add(buildKpiCard("Missing Reqs (COUNT)", lblMissingReqs, Theme.RED));
        add(kpiGrid, BorderLayout.NORTH);

        // Center JOIN report card
        JPanel reportCard = Theme.cardPanel(14);
        reportCard.setLayout(new BorderLayout(0, 10));

        JPanel headRow = new JPanel(new BorderLayout());
        headRow.setBackground(Theme.CARD);
        JLabel title = new JLabel("Student Academic & Billing Summary (Multi-Table JOIN + GROUP BY)");
        title.setFont(Theme.FONT_HEADING);
        title.setForeground(Theme.NAVY);
        JButton btnRefresh = Theme.secondaryButton("Refresh Data");
        btnRefresh.addActionListener(e -> refreshData());
        headRow.add(title, BorderLayout.WEST);
        headRow.add(btnRefresh, BorderLayout.EAST);

        JTable table = new JTable(model);
        Theme.styleTable(table);

        reportCard.add(headRow, BorderLayout.NORTH);
        reportCard.add(new JScrollPane(table), BorderLayout.CENTER);
        add(reportCard, BorderLayout.CENTER);
    }

    private JPanel buildKpiCard(String caption, JLabel valueLabel, java.awt.Color accent) {
        JPanel card = Theme.cardPanel(16);
        card.setLayout(new BorderLayout(0, 8));

        JLabel cap = new JLabel(caption);
        cap.setFont(Theme.FONT_BOLD);
        cap.setForeground(Theme.MUTED);

        valueLabel.setFont(Theme.FONT_KPI);
        valueLabel.setForeground(accent);

        card.add(cap, BorderLayout.NORTH);
        card.add(valueLabel, BorderLayout.CENTER);
        return card;
    }

    public void refreshData() {
        new SwingWorker<DashboardSnapshot, Void>() {
            @Override
            protected DashboardSnapshot doInBackground() throws Exception {
                return new DashboardSnapshot(dao.getMetrics(), dao.findStudentSummaryJoined());
            }

            @Override
            protected void done() {
                try {
                    DashboardSnapshot snap = get();
                    lblStudents.setText(String.valueOf(snap.metrics.totalStudents()));
                    lblAvgGrade.setText(String.format("%.1f", snap.metrics.avgGrade()));
                    lblDuesPaid.setText("PHP " + snap.metrics.duesCollected().toPlainString());
                    lblMissingReqs.setText(String.valueOf(snap.metrics.missingRequirements()));

                    model.setRowCount(0);
                    for (Object[] row : snap.rows) {
                        model.addRow(row);
                    }
                } catch (Exception ex) {
                    JOptionPane.showMessageDialog(
                            DashboardPanel.this,
                            "Could not load dashboard metrics:\n" + ex.getMessage(),
                            "Database Error",
                            JOptionPane.ERROR_MESSAGE
                    );
                }
            }
        }.execute();
    }

    private record DashboardSnapshot(DashboardDAO.Metrics metrics, List<Object[]> rows) {}
}
