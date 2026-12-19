from AnimaDesktop.core.object_manager import DesktopObjectManager
from AnimaDesktop.objects.base_object import BaseObject
from AnimaDesktop.media.image_loader import load_media_frames
from PIL import Image


def test_create_from_file_detects_animated_types():
    manager = DesktopObjectManager()

    png = manager.create_from_file('C:/demo/test.png')
    gif = manager.create_from_file('C:/demo/test.gif')
    mp4 = manager.create_from_file('C:/demo/test.mp4')

    assert png.object_type == 'image'
    assert gif.object_type == 'animated'
    assert mp4.object_type == 'video'


def test_playback_speed_is_saved_and_defaults_for_existing_objects():
    obj = BaseObject(playback_speed=1.75)
    restored = BaseObject.from_dict(obj.to_dict())
    old_project_object = BaseObject.from_dict({"title": "Old animation"})

    assert restored.playback_speed == 1.75
    assert old_project_object.playback_speed == 1.0


def test_remove_background_makes_bg_pixels_transparent(tmp_path):
    path = tmp_path / 'bg.png'
    image = Image.new('RGBA', (10, 10), (0, 255, 0, 255))
    for y in range(2, 8):
        for x in range(2, 8):
            image.putpixel((x, y), (255, 0, 0, 255))
    image.save(path)

    frames = load_media_frames(path, remove_background=True)
    qimage = frames.frames[0].toImage()
    assert qimage.pixelColor(0, 0).alpha() == 0
    assert qimage.pixelColor(5, 5).alpha() == 255
