# -*- coding: utf-8 -*-
"""
数据加密工具模块
"""
import os
from cryptography.fernet import Fernet
import base64

class CryptoUtils:
    """加密工具类"""
    
    def __init__(self, key_file: str):
        self.key_file = key_file
        self.key = self._load_or_create_key()
        self.fernet = Fernet(self.key)
    
    def _load_or_create_key(self) -> bytes:
        """加载或创建加密密钥"""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            # 生成新密钥
            key = Fernet.generate_key()
            os.makedirs(os.path.dirname(self.key_file), exist_ok=True)
            with open(self.key_file, 'wb') as f:
                f.write(key)
            return key
    
    def encrypt_file(self, input_path: str, output_path: str):
        """加密文件"""
        with open(input_path, 'rb') as f:
            data = f.read()
        
        encrypted_data = self.fernet.encrypt(data)
        
        with open(output_path, 'wb') as f:
            f.write(encrypted_data)
    
    def decrypt_file(self, input_path: str, output_path: str):
        """解密文件"""
        with open(input_path, 'rb') as f:
            encrypted_data = f.read()
        
        decrypted_data = self.fernet.decrypt(encrypted_data)
        
        with open(output_path, 'wb') as f:
            f.write(decrypted_data)
    
    def encrypt_string(self, text: str) -> str:
        """加密字符串"""
        encrypted = self.fernet.encrypt(text.encode('utf-8'))
        return base64.b64encode(encrypted).decode('utf-8')
    
    def decrypt_string(self, encrypted_text: str) -> str:
        """解密字符串"""
        encrypted = base64.b64decode(encrypted_text.encode('utf-8'))
        decrypted = self.fernet.decrypt(encrypted)
        return decrypted.decode('utf-8')
