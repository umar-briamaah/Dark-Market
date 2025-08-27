#!/usr/bin/env python3
"""
Working Example - Demonstrates SMS scraper functionality
"""

import json
from datetime import datetime
from typing import List, Dict

class WorkingSMSExample:
    """Working example that demonstrates SMS scraping concepts"""
    
    def __init__(self):
        self.messages = []
        self.generate_sample_data()
    
    def generate_sample_data(self):
        """Generate sample SMS messages for demonstration"""
        sample_messages = [
            {
                'sender': '+1234567890',
                'content': 'Your verification code is 123456. Please enter this code to verify your account.',
                'timestamp': '2024-01-15 14:30:00',
                'message_id': 'msg_001',
                'type': 'verification'
            },
            {
                'sender': '+1987654321',
                'content': 'Welcome to our service! Your account has been successfully created.',
                'timestamp': '2024-01-15 14:25:00',
                'message_id': 'msg_002',
                'type': 'welcome'
            },
            {
                'sender': '+1555123456',
                'content': 'Your order #12345 has been shipped and will arrive in 2-3 business days.',
                'timestamp': '2024-01-15 14:20:00',
                'message_id': 'msg_003',
                'type': 'shipping'
            },
            {
                'sender': '+1444567890',
                'content': 'Security alert: New login detected from London, UK. If this was you, no action needed.',
                'timestamp': '2024-01-15 14:15:00',
                'message_id': 'msg_004',
                'type': 'security'
            },
            {
                'sender': '+1666789012',
                'content': 'Your monthly bill of $29.99 has been processed. Thank you for your business!',
                'timestamp': '2024-01-15 14:10:00',
                'message_id': 'msg_005',
                'type': 'billing'
            }
        ]
        
        for msg in sample_messages:
            msg['scraped_at'] = datetime.now().isoformat()
            self.messages.append(msg)
    
    def filter_messages(self, message_type: str = None, sender_pattern: str = None) -> List[Dict]:
        """Filter messages by type or sender pattern"""
        filtered = self.messages
        
        if message_type:
            filtered = [msg for msg in filtered if msg.get('type') == message_type]
        
        if sender_pattern:
            filtered = [msg for msg in filtered if sender_pattern in msg.get('sender', '')]
        
        return filtered
    
    def search_messages(self, query: str) -> List[Dict]:
        """Search messages by content"""
        query = query.lower()
        results = []
        
        for msg in self.messages:
            if (query in msg.get('content', '').lower() or 
                query in msg.get('sender', '').lower() or
                query in msg.get('type', '').lower()):
                results.append(msg)
        
        return results
    
    def get_message_stats(self) -> Dict:
        """Get statistics about the messages"""
        if not self.messages:
            return {}
        
        types = {}
        senders = {}
        
        for msg in self.messages:
            msg_type = msg.get('type', 'unknown')
            types[msg_type] = types.get(msg_type, 0) + 1
            
            sender = msg.get('sender', 'unknown')
            senders[sender] = senders.get(sender, 0) + 1
        
        return {
            'total_messages': len(self.messages),
            'message_types': types,
            'unique_senders': len(senders),
            'sender_counts': senders,
            'date_range': {
                'earliest': min(msg.get('timestamp', '') for msg in self.messages),
                'latest': max(msg.get('timestamp', '') for msg in self.messages)
            }
        }
    
    def save_messages(self, filename: str = None, format_type: str = 'json'):
        """Save messages to file in different formats"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sample_sms_messages_{timestamp}.{format_type}"
        
        try:
            if format_type == 'json':
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.messages, f, indent=2, ensure_ascii=False)
            
            elif format_type == 'txt':
                with open(filename, 'w', encoding='utf-8') as f:
                    for i, msg in enumerate(self.messages, 1):
                        f.write(f"--- Message {i} ---\n")
                        f.write(f"From: {msg.get('sender', 'Unknown')}\n")
                        f.write(f"Content: {msg.get('content', 'No content')}\n")
                        f.write(f"Time: {msg.get('timestamp', 'Unknown')}\n")
                        f.write(f"Type: {msg.get('type', 'Unknown')}\n")
                        f.write(f"ID: {msg.get('message_id', 'Unknown')}\n\n")
            
            print(f"✓ Messages saved to {filename}")
            return True
            
        except Exception as e:
            print(f"✗ Error saving messages: {e}")
            return False
    
    def display_messages(self, messages: List[Dict] = None, limit: int = None):
        """Display messages in a formatted way"""
        if messages is None:
            messages = self.messages
        
        if limit:
            messages = messages[:limit]
        
        print(f"\nDisplaying {len(messages)} messages:")
        print("=" * 60)
        
        for i, msg in enumerate(messages, 1):
            print(f"\n--- Message {i} ---")
            print(f"From: {msg.get('sender', 'Unknown')}")
            print(f"Content: {msg.get('content', 'No content')}")
            print(f"Time: {msg.get('timestamp', 'Unknown')}")
            print(f"Type: {msg.get('type', 'Unknown')}")
            print(f"ID: {msg.get('message_id', 'Unknown')}")
    
    def simulate_real_time_updates(self, interval: int = 2):
        """Simulate real-time message updates"""
        print(f"\nSimulating real-time message updates every {interval} seconds...")
        print("Press Ctrl+C to stop")
        
        import time
        
        try:
            while True:
                # Simulate new message arrival
                new_message = {
                    'sender': f'+1{5550000000 + len(self.messages)}',
                    'content': f'Simulated message #{len(self.messages) + 1} at {datetime.now().strftime("%H:%M:%S")}',
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'message_id': f'sim_{len(self.messages) + 1:03d}',
                    'type': 'simulated',
                    'scraped_at': datetime.now().isoformat()
                }
                
                self.messages.append(new_message)
                print(f"\n📱 New message received: {new_message['content']}")
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\nSimulation stopped by user")

def main():
    """Main function demonstrating the working example"""
    print("SMS Scraper - Working Example")
    print("=" * 50)
    
    # Create example instance
    example = WorkingSMSExample()
    
    # Display all messages
    example.display_messages()
    
    # Show statistics
    print("\n" + "=" * 50)
    print("Message Statistics:")
    stats = example.get_message_stats()
    print(f"Total messages: {stats.get('total_messages', 0)}")
    print(f"Message types: {stats.get('message_types', {})}")
    print(f"Unique senders: {stats.get('unique_senders', 0)}")
    
    # Demonstrate filtering
    print("\n" + "=" * 50)
    print("Filtering Examples:")
    
    verification_messages = example.filter_messages(message_type='verification')
    print(f"\nVerification messages ({len(verification_messages)}):")
    for msg in verification_messages:
        print(f"  - {msg['content'][:50]}...")
    
    # Demonstrate search
    print("\n" + "=" * 50)
    print("Search Examples:")
    
    security_results = example.search_messages('security')
    print(f"\nMessages containing 'security' ({len(security_results)}):")
    for msg in security_results:
        print(f"  - {msg['content']}")
    
    # Save messages
    print("\n" + "=" * 50)
    print("Saving Messages:")
    example.save_messages(format_type='json')
    example.save_messages(format_type='txt')
    
    # Ask about real-time simulation
    print("\n" + "=" * 50)
    response = input("Would you like to see real-time message simulation? (y/n): ")
    
    if response.lower() == 'y':
        example.simulate_real_time_updates(interval=3)
    
    print("\nExample completed successfully!")

if __name__ == "__main__":
    main()
