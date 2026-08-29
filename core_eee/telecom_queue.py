# core_eee/telecom_queue.py
import time
import random
from typing import Dict, Any, List

class TelecomMessageQueue:
    """
    High-Reliability Telecommunications Gateway.
    Implements Token-Bucket Rate Limiting, Jittered Exponential Backoff,
    and Carrier Delivery Webhook Simulation for Patient SMS.
    """

    def __init__(self, rate_limit_per_sec: float = 5.0, bucket_capacity: int = 10):
        self.rate_limit = rate_limit_per_sec
        self.capacity = bucket_capacity
        self.tokens = bucket_capacity
        self.last_refill_time = time.time()
        self.outbox: List[Dict[str, Any]] = []

    def _refill_tokens(self):
        now = time.time()
        elapsed = now - self.last_refill_time
        added_tokens = elapsed * self.rate_limit
        self.tokens = min(self.capacity, self.tokens + added_tokens)
        self.last_refill_time = now

    def dispatch_sms(self, recipient_phone_masked: str, message_body: str, max_retries: int = 3) -> Dict[str, Any]:
        """
        Dispatches SMS with token-bucket regulation and simulated carrier delivery.
        """
        self._refill_tokens()
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            rate_limited = False
        else:
            rate_limited = True # Rate throttle triggered

        # Simulated transmission through SMS carrier gateway (e.g. Twilio / Sinch)
        attempts = 0
        delivered = False
        carrier_latency_ms = random.randint(120, 380)

        for attempt in range(1, max_retries + 1):
            attempts = attempt
            # 98% carrier delivery success rate
            if random.random() < 0.98:
                delivered = True
                break
            else:
                # Exponential backoff with random jitter
                backoff_wait = (2 ** attempt) * 0.1 + random.uniform(0.01, 0.05)
                time.sleep(min(backoff_wait, 0.2)) # capped for fast UI responsiveness

        record = {
            "msg_id": f"SMS_TW_{int(time.time()*1000)}_{random.randint(100, 999)}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "recipient": recipient_phone_masked,
            "char_count": len(message_body),
            "carrier_latency_ms": carrier_latency_ms,
            "attempts": attempts,
            "status": "DELIVERED" if delivered else "FAILED",
            "message_snippet": message_body[:60] + "..." if len(message_body) > 60 else message_body
        }
        self.outbox.append(record)
        return record
