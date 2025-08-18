import os
from videotrans.tts.__init__ import run, EDGE_TTS
from videotrans.configure import config


def main():
    # Prepare a minimal queue item exactly like app flow
    queue = [
        {
            'role': 'ja-JP-NanamiNeural',
            'text': 'テスト音声',
            'filename': 'test_output/edge_app_path_test',
            'tts_type': EDGE_TTS,
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
        },
    ]

    # Make sure app state allows running
    config.current_status = 'ing'
    config.box_tts = 'ing'
    config.settings['remove_silence'] = False
    # Prefer user-remembered concurrency or default moderate value
    config.settings.setdefault('dubbing_thread', 5)

    # Hard clear any proxies
    for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
        os.environ.pop(k, None)
    os.environ['NO_PROXY'] = '*'
    os.environ['no_proxy'] = '*'

    run(queue_tts=queue, language='ja', inst=None, uuid='edge_app_path_test', play=False, is_test=False)
    print('[APP_PATH] OK')


if __name__ == '__main__':
    main()


