from pdbpp import DefaultConfig


class Config(DefaultConfig):
    sticky_by_default = True
    use_frame_locals = True
    use_hidden_locals = True
    completer_namespace = None
    enable_hidden_frames = True
