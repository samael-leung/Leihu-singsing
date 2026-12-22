"""Run on the target Mac after installing its native requirements profile."""
from pathlib import Path
import importlib
import platform
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

def main():
    assert sys.platform=='darwin','此檢查需要在 Mac 執行。'
    assert sys.version_info[:2]==(3,11),'需要 CPython 3.11。'
    from macos_runtime import architecture,cpu_separator
    arch=architecture()
    for name in ['flask','numpy','soundfile','librosa','pedalboard','torchcrepe','faster_whisper','anthropic','opencc','sudachipy','pypinyin','webview','Quartz']:
        importlib.import_module(name);print('OK',name)
    import torch,torchaudio,ctranslate2,tempfile
    from audio_separator.separator import Separator
    from torchaudio.pipelines import MMS_FA
    assert callable(torchaudio.functional.forced_align)
    assert '*' in MMS_FA.get_dict(star='*')
    scores=torch.full((1,30,3),-1.0).log_softmax(-1)
    path,_=torchaudio.functional.forced_align(scores,torch.tensor([[1,2,1]],dtype=torch.int32),blank=0)
    assert tuple(path.shape)==(1,30)
    assert 'int8' in ctranslate2.get_supported_compute_types('cpu')
    from sudachipy import dictionary
    assert dictionary.Dictionary(dict='small').create().tokenize('歌')
    # No models or songs are downloaded or processed by this check.
    cls=cpu_separator(Separator)
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as directory:
        instance=cls(output_dir=directory,model_file_dir=directory,mdxc_params={'batch_size':None})
        assert instance.torch_device.type=='cpu' and instance.onnx_execution_provider==['CPUExecutionProvider']
    assert (arch=='arm64' and torch.__version__.startswith('2.8.0')) or (arch=='x86_64' and torch.__version__.startswith('2.2.2'))
    print('Mac 套件、CPU 分離、MMS 核心檢查通過：',arch,platform.mac_ver()[0])
if __name__=='__main__':main()
