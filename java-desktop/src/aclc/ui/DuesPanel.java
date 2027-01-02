package aclc.ui;

import aclc.dao.DuesDAO;
import aclc.db.Database;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTabbedPane;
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
 * Council Dues & Receipts screen using JTabbedPane and an explicit multi-step
 * JDBC transaction when paying a monthly due (updates dues_months + inserts receipt).
 */
public class DuesPanel extends JPanel {

    private final DuesDAO dao = new DuesDAO();
    private final Runnable onDataChanged;

    private final JTextField txtSearch = new JTextField(16);
    private final JComboBox<String> cmbChannel = new JComboBox<>(new String[]{"GCash", "Cash"});

    private final DefaultTableModel duesModel = new DefaultTableModel(
            new String[]{"Due ID", "Student ID", "Student Name", "Month", "Amount", "Status", "Ref No", "Paid Date"}, 0
    ) {
        @Override
        public boolean isCellEditable(int row, int column) {
            return false;
        }
    };
    private final JTable duesTable = new JTable(duesModel);

    private final DefaultTableModel receiptsModel = new DefaultTableModel(
            new String[]{"Ref No", "Student ID", "Student Name", "Label", "Amount", "Channel", "Paid At"}, 0
    ) {
        @Override
        public boolean isCellEditable(int row, int column) {
            return false;
        }
    };

    public DuesPanel(Runnable onDataChanged) {
        this.onDataChanged = onDataChanged;
        setLayout(new BorderLayout(0, 14));
        setBackground(Theme.CANVAS);
        setBorder(BorderFactory.createEmptyBorder(18, 20, 18, 20));

        JPanel toolbar = Theme.cardPanel(10);
        toolbar.setLayout(new FlowLayout(FlowLayout.LEFT, 10, 4));
        JButton btnFilter = Theme.primaryButton("Filter");
        JButton btnPay = Theme.primaryButton("Pay Selected Due (Transaction)");
        toolbar.add(new JLabel("Search:"));
        toolbar.add(txtSearch);
        toolbar.add(btnFilter);
        toolbar.add(new JLabel("Channel:"));
        toolbar.add(cmbChannel);
        toolbar.add(btnPay);
        add(toolbar, BorderLayout.NORTH);

        Theme.styleTable(duesTable);
        duesTable.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);

        JTable receiptsTable = new JTable(receiptsModel);
        Theme.styleTable(receiptsTable);

        JTabbedPane tabs = new JTabbedPane();
        tabs.setFont(Theme.FONT_BOLD);
        tabs.addTab("Monthly Dues Obligations", new JScrollPane(duesTable));
        tabs.addTab("Official Receipts Audit Trail", new JScrollPane(receiptsTable));
        add(tabs, BorderLayout.CENTER);

        btnFilter.addActionListener(e -> refreshData());
        btnPay.addActionListener(e -> handlePaySelected());
    }

    public void refreshData() {
        String search = txtSearch.getText();
        new SwingWorker<DuesSnapshot, Void>() {
            @Override
            protected DuesSnapshot doInBackground() throws Exception {
                return new DuesSnapshot(dao.findDuesJoined(search), dao.findReceiptsJoined());
            }

            @Override
            protected void done() {
                try {
                    DuesSnapshot snap = get();
                    duesModel.setRowCount(0);
                    for (Object[] row : snap.dues) duesModel.addRow(row);
                    receiptsModel.setRowCount(0);
                    for (Object[] row : snap.receipts) receiptsModel.addRow(row);
                } catch (Exception ex) {
                    JOptionPane.showMessageDialog(DuesPanel.this, ex.getMessage(), "Dues Error", JOptionPane.ERROR_MESSAGE);
                }
            }
        }.execute();
    }

    private void handlePaySelected() {
        int r = duesTable.getSelectedRow();
        if (r < 0) {
            JOptionPane.showMessageDialog(this, "Select an unpaid due row first.", "No Selection", JOptionPane.WARNING_MESSAGE);
            return;
        }
        long dueId = Long.parseLong(String.valueOf(duesModel.getValueAt(r, 0)));
        String studentName = String.valueOf(duesModel.getValueAt(r, 2));
        String month = String.valueOf(duesModel.getValueAt(r, 3));
        String amount = String.valueOf(duesModel.getValueAt(r, 4));
        String status = String.valueOf(duesModel.getValueAt(r, 5));
        if ("paid".equalsIgnoreCase(status)) {
            JOptionPane.showMessageDialog(this, month + " is already paid.", "Already Paid", JOptionPane.INFORMATION_MESSAGE);
            return;
        }

        String channel = String.valueOf(cmbChannel.getSelectedItem());
        int ok = JOptionPane.showConfirmDialog(
                this,
                "Record payment for " + studentName + " (" + month + ", PHP " + amount + ") via " + channel + "?\n" +
                "Runs as an atomic JDBC transaction (UPDATE dues_months + INSERT receipts).",
                "Confirm Payment Transaction",
                JOptionPane.YES_NO_OPTION
        );
        if (ok != JOptionPane.YES_OPTION) return;

        try {
            String refNo = dao.payDueTransaction(dueId, channel);
            JOptionPane.showMessageDialog(
                    this,
                    "Payment committed atomically!\nReceipt Reference: " + refNo,
                    "Transaction Committed",
                    JOptionPane.INFORMATION_MESSAGE
            );
            refreshData();
            if (onDataChanged != null) onDataChanged.run();
        } catch (SQLException ex) {
            JOptionPane.showMessageDialog(
                    this,
                    "Transaction rolled back:\n" + Database.friendlySqlError(ex),
                    "Transaction Rolled Back",
                    JOptionPane.ERROR_MESSAGE
            );
        }
    }

    private record DuesSnapshot(List<Object[]> dues, List<Object[]> receipts) {}
}
