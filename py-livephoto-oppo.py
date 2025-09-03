import os
import shutil
import exiftool
from PIL import Image

'''
基本逻辑：
先把一张oppo手机拍的照片的exif复制到要合成的图片上（除掉缩略图，将图像大小修改到目标大小）
然后读取视频的大小，将大小写进xmp模板中
然后合成视频

上传到手机的时候如果经o+的手把文件重命名了就会播放失败
图片不是jpeg会播放失败

微信不知道为什么就是无法预览，别的软件都可以。
有个邪修的方法，先发到抖音再下载回来发朋友圈。
'''

SAMPLE_PATH = "E:\\photograph\\livephoto\\live_photo_1756182022954.jpg"

def merge(imgpath,videopath,outputfolderpath,timestamp=0,qual=90):
    # timestamp单位为us

    if not os.path.exists(imgpath):
        print("can't find image from"+imgpath)
        return
    if not os.path.exists(videopath):
        print("can't find video from"+videopath)
        return


    with Image.open(imgpath) as img:
        folder_path = os.path.dirname(imgpath)
        img_name = os.path.splitext(os.path.basename(imgpath))[0]
        output_name = f"live_{img_name}.jpg"
        tmpimg_name = f"tmp_{img_name}.jpeg"
        tmpimg_path = os.path.join(folder_path, tmpimg_name)
        img_width,img_height = img.size

        if not img.format == 'JPEG':
            print("Image format unsupported, trying to convert to JPEG...")
            img.save(tmpimg_path, "JPEG", quality=qual, optimize=True, progressive=True)
        else:
            shutil.copyfile(imgpath, tmpimg_path)


    outputpath = os.path.join(outputfolderpath, output_name)

    # if os.path.exists(outputpath):
    #     choice = input("output path already exists, sure to overwrite? (y/n)")
    #     if choice == 'y':
    #         os.remove(outputpath)
    #     else:
    #         return
    i = 0
    while os.path.exists(outputpath):
        i += 1
        output_name = f"live_{img_name}_{i}.jpg"
        outputpath = os.path.join(outputfolderpath, output_name)

    vid_length = os.path.getsize(videopath)
    # print("vid length:", vid_length)

    ex = exiftool.ExifTool()
    ex.run()
    ex.execute("-all=", "-overwrite_original", tmpimg_path)

    with Image.open(tmpimg_path) as img:
        xmp_data = f"""<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 5.1.0-jc003">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about=""
        xmlns:GCamera="http://ns.google.com/photos/1.0/camera/"
        xmlns:OpCamera="http://ns.oplus.com/photos/1.0/camera/"
        xmlns:Container="http://ns.google.com/photos/1.0/container/"
        xmlns:Item="http://ns.google.com/photos/1.0/container/item/"
      GCamera:MotionPhoto="1"
      GCamera:MotionPhotoVersion="1"
      GCamera:MotionPhotoPresentationTimestampUs="{str(timestamp)}"
      OpCamera:MotionPhotoPrimaryPresentationTimestampUs="{str(timestamp)}"
      OpCamera:MotionPhotoVideoStart="0"
      OpCamera:MotionPhotoVideoEnd="0"
      OpCamera:MotionPhotoOwner="oplus"
      OpCamera:OLivePhotoVersion="2"
      OpCamera:VideoLength="{str(vid_length)}">
      <Container:Directory>
        <rdf:Seq>
          <rdf:li rdf:parseType="Resource">
            <Container:Item
              Item:Mime="image/jpeg"
              Item:Semantic="Primary"
              Item:Length="0"
              Item:Padding="0"/>
          </rdf:li>
          <rdf:li rdf:parseType="Resource">
            <Container:Item
              Item:Mime="video/mp4"
              Item:Semantic="MotionPhoto"
              Item:Length="{str(vid_length)}"
              Item:Padding="0"/>
          </rdf:li>
        </rdf:Seq>
      </Container:Directory>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
"""
        xmp_data = str.encode(xmp_data)
        img.save(tmpimg_path, 'JPEG', xmp=xmp_data, quality=qual, optimize=True, progressive=True)

    ex.execute("-tagsfromfile", SAMPLE_PATH, "-overwrite_original", "-exif:all", tmpimg_path)
    ex.execute(f"-EXIF:imagewidth={img_width}", f"-EXIF:exifimagewidth={img_width}", f"-EXIF:imageheight={img_height}", f"-EXIF:exifimageheight={img_height}", "-overwrite_original", tmpimg_path)
    ex.execute("-ThumbnailImage=", "-overwrite_original", tmpimg_path)
    #也许这里还应该增加一个还原拍摄时间和参数的指令
    #ex.execute("-TagsFromFile", imgpath, "-")

    with open(tmpimg_path,'rb') as img:
        img_data = img.read()
    with open(videopath,'rb') as vid:
        vid_data = vid.read()
    with open(outputpath,'wb') as out:
        out.write(img_data)
        out.write(vid_data)

    print("Output saved to "+outputpath)

    os.remove(tmpimg_path)
    ex.terminate()

    return


if __name__ == '__main__':
    IMAGEPATH = "E:\\photograph\\1\\img1.jpg"
    VIDEOPATH = "E:\\photograph\\1\\redpandacompress_vid1.mp4"
    OUTPUTPATH = "E:\\photograph\\1"
    merge(IMAGEPATH,VIDEOPATH,OUTPUTPATH)

