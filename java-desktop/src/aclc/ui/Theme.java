package aclc.ui;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JPanel;
import javax.swing.JTable;
import javax.swing.border.Border;
import javax.swing.table.JTableHeader;
import java.awt.Color;
import java.awt.Cursor;
import java.awt.Dimension;
import java.awt.Font;

/**
 * ACLC College Ormoc HCI design tokens reused cleanly inside pure Java Swing.
 * Keeps the exact Navy / ACLC Blue / Soft Canvas visual identity required
 * while strictly using standard Swing layout managers (no null positioning).
 */
public final class Theme {

    public static final Color NAVY       = new Color(0x0A, 0x1F, 0x44);
    public static final Color NAVY_HOVER = new Color(0x13, 0x2F, 0x61);
    public static final Color BLUE       = new Color(0x0C, 0x58, 0xD3);
    public static final Color BLUE_SOFT  = new Color(0xDE, 0xEC, 0xFD);
    public static final Color CANVAS     = new Color(0xF4, 0xF7, 0xFC);
    public static final Color CARD       = Color.WHITE;
    public static final Color BORDER     = new Color(0xDF, 0xE7, 0xF3);
    public static final Color TEXT       = new Color(0x0A, 0x1F, 0x44);
    public static final Color MUTED      = new Color(0x64, 0x74, 0x8B);
    public static final Color GREEN      = new Color(0x16, 0xA3, 0x4A);
    public static final Color GREEN_SOFT = new Color(0xDC, 0xFC, 0xE7);
    public static final Color RED        = new Color(0xDC, 0x26, 0x26);
    public static final Color RED_SOFT   = new Color(0xFE, 0xE2, 0xE2);
    public static final Color AMBER      = new Color(0xB4, 0x53, 0x09);
    public static final Color AMBER_SOFT = new Color(0xFE, 0xF3, 0xC7);

    public static final Font FONT_TITLE   = new Font("SansSerif", Font.BOLD, 20);
    public static final Font FONT_HEADING = new Font("SansSerif", Font.BOLD, 15);
    public static final Font FONT_BODY    = new Font("SansSerif", Font.PLAIN, 13);
    public static final Font FONT_BOLD    = new Font("SansSerif", Font.BOLD, 13);
    public static final Font FONT_KPI     = new Font("SansSerif", Font.BOLD, 28);

    private Theme() {}

    public static Border cardBorder(int pad) {
        return BorderFactory.createCompoundBorder(
                BorderFactory.createLineBorder(BORDER, 1, true),
                BorderFactory.createEmptyBorder(pad, pad, pad, pad)
        );
    }

    public static JPanel cardPanel(int pad) {
        JPanel p = new JPanel();
        p.setBackground(CARD);
        p.setBorder(cardBorder(pad));
        return p;
    }

    public static JButton primaryButton(String text) {
        JButton b = new JButton(text);
        b.setBackground(BLUE);
        b.setForeground(Color.WHITE);
        b.setFont(FONT_BOLD);
        b.setFocusPainted(false);
        b.setOpaque(true);
        b.setBorderPainted(false);
        b.setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
        b.setBorder(BorderFactory.createEmptyBorder(9, 16, 9, 16));
        return b;
    }

    public static JButton secondaryButton(String text) {
        JButton b = new JButton(text);
        b.setBackground(BLUE_SOFT);
        b.setForeground(NAVY);
        b.setFont(FONT_BOLD);
        b.setFocusPainted(false);
        b.setOpaque(true);
        b.setBorderPainted(false);
        b.setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
        b.setBorder(BorderFactory.createEmptyBorder(9, 14, 9, 14));
        return b;
    }

    public static JButton dangerButton(String text) {
        JButton b = new JButton(text);
        b.setBackground(RED_SOFT);
        b.setForeground(RED);
        b.setFont(FONT_BOLD);
        b.setFocusPainted(false);
        b.setOpaque(true);
        b.setBorderPainted(false);
        b.setCursor(Cursor.getPredefinedCursor(Cursor.HAND_CURSOR));
        b.setBorder(BorderFactory.createEmptyBorder(9, 14, 9, 14));
        return b;
    }

    public static void styleTable(JTable table) {
        table.setRowHeight(30);
        table.setFont(FONT_BODY);
        table.setForeground(TEXT);
        table.setBackground(CARD);
        table.setGridColor(BORDER);
        table.setShowVerticalLines(false);
        table.setSelectionBackground(BLUE_SOFT);
        table.setSelectionForeground(NAVY);
        table.setFillsViewportHeight(true);

        JTableHeader header = table.getTableHeader();
        header.setBackground(NAVY);
        header.setForeground(Color.WHITE);
        header.setFont(FONT_BOLD);
        header.setPreferredSize(new Dimension(header.getPreferredSize().width, 34));
        header.setReorderingAllowed(false);
    }
}
