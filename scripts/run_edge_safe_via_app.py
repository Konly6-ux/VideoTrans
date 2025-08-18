import os
from videotrans.tts.__init__ import run, EDGE_TTS_SAFE
from videotrans.configure import config


def main():
    queue = [
        {
            'role': 'ja-JP-NanamiNeural',
            'text': 'テスト音声（安全モード）',
            'filename': 'test_output/edge_app_safe_test',
            'tts_type': EDGE_TTS_SAFE,
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
        },
    ]

    config.current_status = 'ing'
    config.box_tts = 'ing'
    config.settings['remove_silence'] = False

    # 强制无代理
    for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
        os.environ.pop(k, None)
    os.environ['NO_PROXY'] = '*'
    os.environ['no_proxy'] = '*'

    run(queue_tts=queue, language='ja', inst=None, uuid='edge_app_safe', play=False, is_test=False)
    print('[SAFE] Run finished')


if __name__ == '__main__':
    main()


