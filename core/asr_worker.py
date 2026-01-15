# -*- coding: utf-8 -*-
"""
语音识别工作线程 - 使用 faster-whisper 和 sounddevice
"""
import numpy as np
import sounddevice as sd
from PySide6.QtCore import QThread, Signal
from faster_whisper import WhisperModel
import config

class ASRWorker(QThread):
    """语音识别工作线程"""
    
    text_ready = Signal(str)
    error_occurred = Signal(str)
    
    def __init__(self, model_size: str = "base"):
        super().__init__()
        self.model_size = model_size
        self.is_running = False
        self.model = None
        
    def initialize_model(self):
        """初始化语音识别模型"""
        try:
            # faster-whisper 会自动下载模型
            self.model = WhisperModel(
                self.model_size, 
                device="cpu", 
                compute_type="int8"  # 使用量化以提高性能
            )
            return True
        except Exception as e:
            self.error_occurred.emit(f"模型初始化失败: {str(e)}")
            return False
    
    def run(self):
        """运行语音识别"""
        if not self.initialize_model():
            return
        
        self.is_running = True
        
        try:
            # 录音缓冲区
            audio_frames = []
            max_frames = int(config.SAMPLE_RATE * 5)  # 5秒最大
            
            while self.is_running:
                # 录音 2 秒
                duration = 2.0
                recording = sd.rec(
                    int(duration * config.SAMPLE_RATE), 
                    samplerate=config.SAMPLE_RATE, 
                    channels=config.CHANNELS,
                    dtype=np.float32
                )
                sd.wait()
                
                # 转换为单声道
                if config.CHANNELS > 1:
                    audio_np = np.mean(recording, axis=1)
                else:
                    audio_np = recording.flatten()
                
                # 识别
                segments, info = self.model.transcribe(
                    audio_np, 
                    language="zh", 
                    beam_size=5,
                    vad_filter=True,  # 使用VAD过滤
                    vad_parameters=dict(threshold=0.5, min_speech_duration_ms=250)
                )
                
                # 获取完整文本
                text = ""
                for segment in segments:
                    text += segment.text
                
                if text.strip():
                    self.text_ready.emit(text.strip())
                
        except Exception as e:
            self.error_occurred.emit(f"语音识别错误: {str(e)}")
    
    def stop(self):
        """停止语音识别"""
        self.is_running = False


class ASRManager:
    """语音识别管理器（简化版，用于按钮触发）"""
    
    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self.model = None
        self.is_initialized = False
    
    def initialize(self):
        """初始化"""
        try:
            self.model = WhisperModel(
                self.model_size, 
                device="cpu", 
                compute_type="int8"
            )
            self.is_initialized = True
            return True, "初始化成功"
        except Exception as e:
            return False, f"初始化失败: {str(e)}"
    
    def recognize_from_mic(self, duration: int = 3) -> str:
        """从麦克风录音并识别"""
        if not self.is_initialized:
            success, msg = self.initialize()
            if not success:
                return f"错误: {msg}"
        
        try:
            # 录音
            recording = sd.rec(
                int(duration * config.SAMPLE_RATE), 
                samplerate=config.SAMPLE_RATE, 
                channels=config.CHANNELS,
                dtype=np.float32
            )
            sd.wait()
            
            # 转换为单声道
            if config.CHANNELS > 1:
                audio_np = np.mean(recording, axis=1)
            else:
                audio_np = recording.flatten()
            
            # 识别
            segments, info = self.model.transcribe(
                audio_np, 
                language="zh", 
                beam_size=5,
                vad_filter=True,
                vad_parameters=dict(threshold=0.5, min_speech_duration_ms=250)
            )
            
            # 获取文本
            text = ""
            for segment in segments:
                text += segment.text
            
            return text.strip()
            
        except Exception as e:
            return f"识别错误: {str(e)}"
