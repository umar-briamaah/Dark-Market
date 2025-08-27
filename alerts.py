import asyncio
from datetime import datetime
from typing import List, Dict, Any
from loguru import logger
from rich.console import Console
from rich.panel import Panel
import aiohttp
import json

from config import Config, NOTIFICATION_CHANNELS
from models import ThreatIncident, Alert, get_session

console = Console()

class AlertManager:
    def __init__(self):
        self.session = get_session()
        self.console = Console()
        
    async def process_threats(self, threats: List[ThreatIncident]):
        """Process new threats and generate appropriate alerts"""
        for threat in threats:
            try:
                # Determine if alert should be generated
                if self.should_alert(threat):
                    alert = await self.create_alert(threat)
                    await self.send_alert(alert, threat)
                    
            except Exception as e:
                logger.error(f"Error processing threat alert: {str(e)}")
    
    def should_alert(self, threat: ThreatIncident) -> bool:
        """Determine if a threat warrants an alert"""
        # Always alert on CRITICAL threats
        if threat.severity == "CRITICAL":
            return True
        
        # Alert on HIGH severity threats
        if threat.severity == "HIGH":
            return True
        
        # Alert on threats with high view counts
        if threat.views > Config.ALERT_THRESHOLD_VIEWS:
            return True
        
        # Alert on large data leaks
        if threat.size and self.parse_size(threat.size) > self.parse_size(Config.ALERT_THRESHOLD_SIZE):
            return True
        
        return False
    
    def parse_size(self, size_str: str) -> int:
        """Parse size string to bytes for comparison"""
        if not size_str:
            return 0
            
        size_str = size_str.upper().strip()
        
        # Extract number and unit
        import re
        match = re.match(r'(\d+\.?\d*)\s*([KMGT]?B)', size_str)
        if not match:
            return 0
            
        number = float(match.group(1))
        unit = match.group(2)
        
        multipliers = {
            'B': 1,
            'KB': 1024,
            'MB': 1024**2,
            'GB': 1024**3,
            'TB': 1024**4
        }
        
        return int(number * multipliers.get(unit, 1))
    
    async def create_alert(self, threat: ThreatIncident) -> Alert:
        """Create an alert record for a threat"""
        alert_message = self.generate_alert_message(threat)
        
        alert = Alert(
            incident_id=threat.id,
            alert_type="threat_detected",
            message=alert_message,
            severity=threat.severity
        )
        
        self.session.add(alert)
        self.session.commit()
        
        return alert
    
    def generate_alert_message(self, threat: ThreatIncident) -> str:
        """Generate a human-readable alert message"""
        message_parts = [
            f"🚨 THREAT ALERT: {threat.threat_type.upper()}",
            f"Severity: {threat.severity}",
            f"Source: {threat.source}",
            f"Content: {threat.content[:200]}...",
        ]
        
        if threat.author:
            message_parts.append(f"Author: {threat.author}")
        
        if threat.size:
            message_parts.append(f"Size: {threat.size}")
        
        if threat.views:
            message_parts.append(f"Views: {threat.views}")
        
        message_parts.append(f"Detection Date: {threat.detection_date.strftime('%Y-%m-%d %H:%M')}")
        message_parts.append(f"Alert Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
        
        return "\n".join(message_parts)
    
    async def send_alert(self, alert: Alert, threat: ThreatIncident):
        """Send alert through configured channels"""
        try:
            # Send to console
            if NOTIFICATION_CHANNELS["console"]:
                await self.send_console_alert(alert, threat)
            
            # Send to Telegram
            if NOTIFICATION_CHANNELS["telegram"] and Config.TELEGRAM_BOT_TOKEN:
                await self.send_telegram_alert(alert, threat)
            
            # Send webhook
            if NOTIFICATION_CHANNELS["webhook"] and Config.WEBHOOK_URL:
                await self.send_webhook_alert(alert, threat)
            
            # Mark alert as sent
            alert.sent = True
            alert.sent_at = datetime.utcnow()
            self.session.commit()
            
        except Exception as e:
            logger.error(f"Error sending alert: {str(e)}")
    
    async def send_console_alert(self, alert: Alert, threat: ThreatIncident):
        """Display alert in console"""
        console.print(Panel.fit(
            f"🚨 THREAT ALERT\n\n{alert.message}",
            style="bold red",
            title="🔴 HIGH PRIORITY"
        ))
    
    async def send_telegram_alert(self, alert: Alert, threat: ThreatIncident):
        """Send alert via Telegram bot"""
        try:
            if not Config.TELEGRAM_BOT_TOKEN or not Config.TELEGRAM_CHAT_ID:
                logger.warning("Telegram bot not configured")
                return
            
            message = f"🚨 *THREAT ALERT*\n\n{alert.message}"
            
            # Format for Telegram Markdown
            message = message.replace("*", "**")
            
            url = f"https://api.telegram.org/bot{Config.TELEGRAM_BOT_TOKEN}/sendMessage"
            data = {
                "chat_id": Config.TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "Markdown"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as response:
                    if response.status == 200:
                        logger.info("Telegram alert sent successfully")
                    else:
                        logger.error(f"Failed to send Telegram alert: {response.status}")
                        
        except Exception as e:
            logger.error(f"Error sending Telegram alert: {str(e)}")
    
    async def send_webhook_alert(self, alert: Alert, threat: ThreatIncident):
        """Send alert via webhook"""
        try:
            if not Config.WEBHOOK_URL:
                logger.warning("Webhook URL not configured")
                return
            
            payload = {
                "alert_id": alert.id,
                "incident_id": threat.id,
                "threat_type": threat.threat_type,
                "severity": threat.severity,
                "source": threat.source,
                "content": threat.content,
                "author": threat.author,
                "size": threat.size,
                "views": threat.views,
                "detection_date": threat.detection_date.isoformat(),
                "alert_time": datetime.utcnow().isoformat(),
                "message": alert.message
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(Config.WEBHOOK_URL, json=payload) as response:
                    if response.status in [200, 201]:
                        logger.info("Webhook alert sent successfully")
                    else:
                        logger.error(f"Failed to send webhook alert: {response.status}")
                        
        except Exception as e:
            logger.error(f"Error sending webhook alert: {str(e)}")
    
    async def get_pending_alerts(self) -> List[Alert]:
        """Get all pending alerts that haven't been sent"""
        return self.session.query(Alert).filter(Alert.sent == False).all()
    
    async def resend_failed_alerts(self):
        """Attempt to resend failed alerts"""
        pending_alerts = await self.get_pending_alerts()
        
        if pending_alerts:
            console.print(f"🔄 Attempting to resend {len(pending_alerts)} failed alerts...")
            
            for alert in pending_alerts:
                threat = self.session.query(ThreatIncident).filter(
                    ThreatIncident.id == alert.incident_id
                ).first()
                
                if threat:
                    await self.send_alert(alert, threat)
                else:
                    logger.warning(f"Threat incident {alert.incident_id} not found for alert {alert.id}")
        
        else:
            console.print("✅ No pending alerts to resend")
    
    def display_alert_summary(self):
        """Display a summary of recent alerts"""
        recent_alerts = self.session.query(Alert).order_by(Alert.created_at.desc()).limit(10).all()
        
        if not recent_alerts:
            console.print("No recent alerts to display")
            return
        
        console.print(Panel.fit("📊 Recent Alert Summary", style="bold blue"))
        
        for alert in recent_alerts:
            status = "✅ SENT" if alert.sent else "⏳ PENDING"
            console.print(f"🔔 Alert {alert.id}: {alert.severity} - {status}")
            console.print(f"   {alert.message[:100]}...")
            console.print("")

if __name__ == "__main__":
    # Test alert manager
    alert_manager = AlertManager()
    asyncio.run(alert_manager.resend_failed_alerts())
