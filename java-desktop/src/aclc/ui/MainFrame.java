package aclc.ui;

import aclc.db.Database;

import javax.swing.BorderFactory;
import javax.swing.Box;
import javax.swing.BoxLayout;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.SwingConstants;
import javax.swing.SwingWorker;
import java.awt.BorderLayout;
import java.awt.CardLayout;
import java.awt.Color;
import java.awt.Cursor;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Main application window using structured BorderLayout + CardLayout (zero null layouts).
 * Runs startup MySQL connectivity check on a background SwingWorker so the UI never freezes.
 */
public class MainFrame extends JFrame {

    private final CardLayout cardLayout = new CardLayout();
    private final JPanel contentArea = new JPanel(cardLayout);
    private final JLabel lblPageTitle = new JLabel("Dashboard");
    private final JLabel lblDbStatus = new JLabel("Connecting to MySQL...");
    private final Map<String, JButton> navButtons = new LinkedHashMap<>();

    private final DashboardPanel dashboardPanel;
    private final StudentsPanel studentsPanel;
    private final GradesPanel gradesPanel;
    private final RequirementsPanel requirementsPanel;
    private final DuesPanel duesPanel;

    public MainFrame() {
        super("ACLC College Ormoc — Student Portal & SMIS (Java Swing + MySQL 8.4)");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setMinimumSize(new Dimension(1080, 680));
        setSize(1220, 740);
        setLocationRelativeTo(null);
        setLayout(new BorderLayout());

        Runnable refreshAll = this::refreshAllPanels;
        dashboardPanel = new DashboardPanel();
        studentsPanel = new StudentsPanel(refreshAll);
        gradesPanel = new GradesPanel(refreshAll);
        requirementsPanel = new RequirementsPanel(refreshAll);
        duesPanel = new DuesPanel(refreshAll);

        contentArea.add(dashboardPanel, "Dashboard");
        contentArea.add(studentsPanel, "Students");
        contentArea.add(gradesPanel, "Grades");
        contentArea.add(requirementsPanel, "Requirements");
        contentArea.add(duesPanel, "Dues & Receipts");

        add(buildSidebar(), BorderLayout.WEST);

        JPanel rightWrapper = new JPanel(new BorderLayout());
        rightWrapper.add(buildTopBar(), BorderLayout.NORTH);
        rightWrapper.add(contentArea, BorderLayout.CENTER);
        add(rightWrapper, BorderLayout.CENTER);

        switchView("Dashboard");
        checkDatabaseAsync();
    }

    private JPanel buildSidebar() {
        JPanel side = new JPanel();
        side.setPreferredSize(new Dimension(228, 0));
        side.setBackground(Theme.NAVY);
        side.setLayout(new BoxLayout(side, BoxLayout.Y_AXIS));
        side.setBorder(BorderFactory.createEmptyBorder(22, 16, 20, 16));

        JLabel brand = new JLabel("ACLC ORMOC");
        brand.setFont(Theme.FONT_TITLE);
        brand.setForeground(Color.WHITE);
        brand.setAlignmentX(LEFT_ALIGNMENT);

        JLabel sub = new JLabel("Student Portal · SMIS");
        sub.setFont(Theme.FONT_BODY);
        sub.setForeground(new Color(0x93, 0xA7, 0xC8));
        sub.setAlignmentX(LEFT_ALIGNMENT);

        side.add(brand);
        side.add(Box.createVerticalStrut(4));
        side.add(sub);
        side.add(Box.createVerticalStrut(26));

        String[] views = {"Dashboard", "Students", "Grades", "Requirements", "Dues & Receipts"};
        for (String name : views) {
            JButton btn = new JButton(name);
            btn.setHorizontalAlignment(SwingConstants.LEFT);
            btn.setMaximumSize(new Dimension(Integer.MAX_VALUE, 42));
            btn.setFont(Theme.FONT_BOLD);
            btn.setFocusPainted(false);
            btn.setBorderPainted(false);
            btn.setOpaque(true);
            btn.setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
            btn.setBorder(BorderFactory.createEmptyBorder(10, 14, 10, 14));
            btn.addActionListener(e -> switchView(name));
            btn.setAlignmentX(LEFT_ALIGNMENT);
            navButtons.put(name, btn);
            side.add(btn);
            side.add(Box.createVerticalStrut(6));
        }

        side.add(Box.createVerticalGlue());
        JLabel footer = new JLabel("<html><span style='color:#93a7c8;font-size:11px'>Java 17 · Swing · JDBC<br/>MySQL Server 8.4</span></html>");
        footer.setAlignmentX(LEFT_ALIGNMENT);
        side.add(footer);
        return side;
    }

    private JPanel buildTopBar() {
        JPanel top = new JPanel(new BorderLayout());
        top.setBackground(Color.WHITE);
        top.setBorder(BorderFactory.createCompoundBorder(
                BorderFactory.createMatteBorder(0, 0, 1, 0, Theme.BORDER),
                BorderFactory.createEmptyBorder(12, 22, 12, 22)
        ));

        lblPageTitle.setFont(Theme.FONT_TITLE);
        lblPageTitle.setForeground(Theme.NAVY);

        JPanel statusRight = new JPanel(new FlowLayout(FlowLayout.RIGHT, 10, 0));
        statusRight.setBackground(Color.WHITE);
        lblDbStatus.setOpaque(true);
        lblDbStatus.setBackground(Theme.AMBER_SOFT);
        lblDbStatus.setForeground(Theme.AMBER);
        lblDbStatus.setFont(Theme.FONT_BOLD);
        lblDbStatus.setBorder(BorderFactory.createEmptyBorder(6, 12, 6, 12));

        JButton btnReconnect = Theme.secondaryButton("Reconnect");
        btnReconnect.addActionListener(e -> checkDatabaseAsync());

        statusRight.add(lblDbStatus);
        statusRight.add(btnReconnect);

        top.add(lblPageTitle, BorderLayout.WEST);
        top.add(statusRight, BorderLayout.EAST);
        return top;
    }

    private void switchView(String name) {
        lblPageTitle.setText(name);
        cardLayout.show(contentArea, name);
        for (Map.Entry<String, JButton> entry : navButtons.entrySet()) {
            boolean active = entry.getKey().equals(name);
            JButton b = entry.getValue();
            b.setBackground(active ? Theme.BLUE : Theme.NAVY);
            b.setForeground(active ? Color.WHITE : new Color(0xCB, 0xD5, 0xE1));
        }
    }

    private void checkDatabaseAsync() {
        lblDbStatus.setText("Connecting to MySQL...");
        lblDbStatus.setBackground(Theme.AMBER_SOFT);
        lblDbStatus.setForeground(Theme.AMBER);

        new SwingWorker<Database.ConnectionResult, Void>() {
            @Override
            protected Database.ConnectionResult doInBackground() {
                return Database.testConnection();
            }

            @Override
            protected void done() {
                try {
                    Database.ConnectionResult res = get();
                    lblDbStatus.setText(res.message());
                    if (res.connected()) {
                        lblDbStatus.setBackground(Theme.GREEN_SOFT);
                        lblDbStatus.setForeground(Theme.GREEN);
                        refreshAllPanels();
                    } else {
                        lblDbStatus.setBackground(Theme.RED_SOFT);
                        lblDbStatus.setForeground(Theme.RED);
                    }
                } catch (Exception ex) {
                    lblDbStatus.setText("Connection error: " + ex.getMessage());
                    lblDbStatus.setBackground(Theme.RED_SOFT);
                    lblDbStatus.setForeground(Theme.RED);
                }
            }
        }.execute();
    }

    private void refreshAllPanels() {
        dashboardPanel.refreshData();
        studentsPanel.refreshData();
        gradesPanel.refreshData();
        requirementsPanel.refreshData();
        duesPanel.refreshData();
    }
}
