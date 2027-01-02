package aclc;

import aclc.ui.MainFrame;

import javax.swing.SwingUtilities;
import javax.swing.UIManager;

/**
 * Entry point for the ACLC College Ormoc Java Swing + JDBC + MySQL desktop application.
 */
public class Main {
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            try {
                UIManager.setLookAndFeel(UIManager.getCrossPlatformLookAndFeelClassName());
            } catch (Exception ignored) {
                // Default Swing look and feel is fine.
            }
            MainFrame frame = new MainFrame();
            frame.setVisible(true);
        });
    }
}
