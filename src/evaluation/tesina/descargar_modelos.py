"""Descarga de Hugging Face los cinco modelos que usa src/evaluation/tesina/inferir.py."""
from pathlib import Path
from huggingface_hub import snapshot_download
R = Path(__file__).resolve().parents[3]; M = R / 'models'
NO = ['*.bin', '*.h5', '*.msgpack']
snapshot_download('cs21004/robertuito-toxicidad-sv', local_dir=M / 'v3.6.0' / 'semilla_42' / 'modelo', ignore_patterns=NO)
snapshot_download('cs21004/robertuito-toxicidad-sv', revision='v3.4.0', local_dir=M / 'v3.4.0' / 'semilla_42' / 'modelo', ignore_patterns=NO)
snapshot_download('caeher/mbert-toxicidad-sv-v2', local_dir=M / 'mbert-toxicidad-sv-v2', ignore_patterns=NO)
snapshot_download('TheArbite/xlmr-large-hateval-hate-speech-sv', local_dir=M / 'xlmr_hateval', ignore_patterns=NO)
snapshot_download('TheArbite/xlmr-large-v2-hate-speech-sv', local_dir=M / 'xlmr_large_v2', ignore_patterns=NO)
