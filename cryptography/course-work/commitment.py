"""
Модуль для реализации схемы коммитментов на основе hash-функций.
Используется в протоколе доказательства с нулевым знанием.
"""

import hashlib
import secrets


class CommitmentScheme:
    """
    Схема коммитментов на основе HMAC-SHA256.
    Позволяет доказывающему зафиксировать значение без его раскрытия,
    а затем раскрыть его вместе с доказательством корректности.
    """
    
    def __init__(self):
        """Инициализация схемы коммитментов."""
        pass
    
    def commit(self, value, randomness=None):
        """
        Создание коммитмента для заданного значения.
        
        Args:
            value: Значение для коммитмента (будет преобразовано в строку)
            randomness (bytes, optional): Случайное значение для коммитмента.
                                         Если не указано, генерируется автоматически.
        
        Returns:
            tuple: (commitment, randomness) - коммитмент и случайное значение
        """
        if randomness is None:
            # Генерируем случайное значение длиной 32 байта
            randomness = secrets.token_bytes(32)
        
        # Преобразуем значение в байты
        value_bytes = str(value).encode('utf-8')
        
        # Создаём коммитмент используя HMAC-SHA256
        # Используем случайное значение как ключ
        hmac = hashlib.pbkdf2_hmac('sha256', value_bytes, randomness, 100000)
        
        # Коммитмент = hash(значение || случайность)
        combined = value_bytes + randomness
        commitment = hashlib.sha256(combined).hexdigest()
        
        return commitment, randomness
    
    def verify(self, commitment, value, randomness):
        """
        Проверка корректности коммитмента.
        
        Args:
            commitment (str): Коммитмент для проверки
            value: Значение, которое должно быть зафиксировано
            randomness (bytes): Случайное значение, использованное при создании коммитмента
        
        Returns:
            bool: True, если коммитмент корректен, False иначе
        """
        # Вычисляем коммитмент заново
        value_bytes = str(value).encode('utf-8')
        combined = value_bytes + randomness
        computed_commitment = hashlib.sha256(combined).hexdigest()
        
        # Сравниваем коммитменты (постоянное время для защиты от timing attacks)
        return secrets.compare_digest(commitment, computed_commitment)
    
    def create_commitments(self, values):
        """
        Создание коммитментов для списка значений.
        
        Args:
            values (list): Список значений для коммитментов
        
        Returns:
            tuple: (commitments, randomnesses) - списки коммитментов и случайных значений
        """
        commitments = []
        randomnesses = []
        
        for value in values:
            commitment, randomness = self.commit(value)
            commitments.append(commitment)
            randomnesses.append(randomness)
        
        return commitments, randomnesses

