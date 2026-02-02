class KeyRotator:
    """Simple round-robin key manager"""
    def __init__(self, keys):
        self.keys = keys
        
    def get_key(self, index):
        """Returns a key based on the task index"""
        # If we have 10 keys, task 0 gets key 0, task 11 gets key 1
        return self.keys[index % len(self.keys)]