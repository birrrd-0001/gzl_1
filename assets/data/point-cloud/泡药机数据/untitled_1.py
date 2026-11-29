import uos
import time
import image
from media.sensor import *
from media.display import *
from media.media import *
import ybUtils.YbKey as YbKey

# 保存路径
save_path = "/data/snapshot/"
prefix = time.ticks_us() % 10000
i = 1

def ensure_dir(directory):
    if not directory or directory == '/':
        return
    directory = directory.rstrip('/')
    try:
        uos.stat(directory)
        print(f'目录已存在: {directory}')
        return
    except OSError:
        if '/' in directory:
            parent = directory[:directory.rindex('/')]
            if parent and parent != directory:
                ensure_dir(parent)
        try:
            uos.mkdir(directory)
            print(f'已创建目录: {directory}')
        except OSError as e:
            try:
                uos.stat(directory)
                print(f'目录已被其他进程创建: {directory}')
            except:
                print(f'创建目录时出错: {e}')
    except Exception as e:
        print(f'处理目录时出错: {e}')

if __name__ == "__main__":
    sensor = None
    try:
        key = YbKey.YbKey()
        sensor = Sensor()
        sensor.reset()

        sensor.set_framesize(width = 640, height = 480, chn = CAM_CHN_ID_1)
        sensor.set_pixformat(Sensor.RGB565, chn = CAM_CHN_ID_1)

        Display.init(Display.ST7701, width=640, height=480, to_ide = True)
        MediaManager.init()
        sensor.run()

        last_status = False
        while True:
            img = sensor.snapshot(chn = CAM_CHN_ID_1)
            img2 = image.Image(640, 480, image.RGB565)
            img2.clear()
            img2.copy_from(img)

            img2.draw_string_advanced(10, 10, 30, "存储目录: " + str(prefix)+", 照片 " + str(i) + " ", color=(255, 0, 0))
            img2.draw_string_advanced(10, 45, 30, "Save Folder: " + str(prefix)+" , photo: " + str(i) + " ", color=(255, 0, 0))
            Display.show_image(img2, 0, 0, Display.LAYER_OSD2)

            press = key.is_pressed()
            if press == 1:
                if last_status == False:
                    last_status = True
                    full_dir = save_path + str(prefix) + "/"
                    ensure_dir(full_dir)
                    path = full_dir + str(i) + ".jpg"
                    i = i + 1
                    print(path)
                    img.save(path)
                    print("✅ 已保存至：" + path)
                    time.sleep_ms(1)
            else:
                last_status = False

    except KeyboardInterrupt as e:
        print(f"用户停止程序")
    except BaseException as e:
        print(f"发生异常: '{e}'")
    finally:
        if isinstance(sensor, Sensor):
            sensor.stop()
        Display.deinit()
        uos.exitpoint(os.EXITPOINT_ENABLE_SLEEP)
        time.sleep_ms(100)
        MediaManager.deinit()
