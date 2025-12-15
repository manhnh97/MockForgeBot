"""
Identity tracker to freeze identity per request - prevent reuse of names, emails, and email domains
"""
from typing import Set
import threading
import random

class IdentityTracker:
    def __init__(self):
        self.used_names: Set[str] = set()
        self.used_emails: Set[str] = set()
        self.used_email_domains: Set[str] = set()
        self.lock = threading.Lock()
    
    def reset(self):
        """Reset tracker for new request"""
        with self.lock:
            self.used_names.clear()
            self.used_emails.clear()
            self.used_email_domains.clear()
    
    def is_name_used(self, name: str) -> bool:
        """Check if name has been used"""
        with self.lock:
            return name.lower() in self.used_names
    
    def add_name(self, name: str):
        """Mark name as used"""
        with self.lock:
            self.used_names.add(name.lower())
    
    def is_email_used(self, email: str) -> bool:
        """Check if email has been used"""
        with self.lock:
            return email.lower() in self.used_emails
    
    def add_email(self, email: str):
        """Mark email as used"""
        with self.lock:
            self.used_emails.add(email.lower())
    
    def is_domain_used(self, domain: str) -> bool:
        """Check if email domain has been used"""
        with self.lock:
            return domain.lower() in self.used_email_domains
    
    def add_domain(self, domain: str):
        """Mark email domain as used"""
        with self.lock:
            self.used_email_domains.add(domain.lower())
    
    def get_unused_domain(self, available_domains: list) -> str:
        """Get an unused domain from available list"""
        with self.lock:
            unused = [d for d in available_domains if d.lower() not in self.used_email_domains]
            if unused:
                domain = random.choice(unused)
                self.used_email_domains.add(domain.lower())
                return domain
            # If all used, return default fallback
            return "gmail.com"

# Global tracker instance
tracker = IdentityTracker()

