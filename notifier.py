"""
notifier.py
Sends a Windows 11 toast notification and auto-opens the generated PDF.
Uses PowerShell to fire the toast — no external Python packages needed.
"""

import logging
import os
import subprocess

logger = logging.getLogger(__name__)


def send_notification(brief_path: str, today_str: str):
    """Fire a Windows toast notification via PowerShell."""
    title = f"Bartending Brief Ready - {today_str}"
    body  = f"Your daily briefing is ready. Opening now."
    ps_script = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        "$n = New-Object System.Windows.Forms.NotifyIcon; "
        "$n.Icon = [System.Drawing.SystemIcons]::Information; "
        "$n.Visible = $true; "
        f"$n.ShowBalloonTip(10000, '{title}', '{body}', "
        "[System.Windows.Forms.ToolTipIcon]::Info); "
        "Start-Sleep -Seconds 11; "
        "$n.Dispose()"
    )
    try:
        subprocess.Popen(
            ["powershell", "-WindowStyle", "Hidden", "-Command", ps_script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        logger.info("Notification sent via PowerShell.")
    except Exception as e:
        logger.warning("Notification failed: %s", e)


def open_pdf(brief_path: str):
    """Open the PDF with the default Windows PDF viewer."""
    try:
        os.startfile(brief_path)
        logger.info("PDF auto-opened: %s", brief_path)
    except Exception as e:
        logger.warning("Could not auto-open PDF: %s", e)
