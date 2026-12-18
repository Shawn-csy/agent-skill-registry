from engine import Image
def luminance(pixel):
    c=[n/255 for n in pixel]
    return sum(w*(u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4) for u,w in zip(c,(.2126,.7152,.0722)))
def ink(pic,zone,choices,minimum=4.5):
    """Opaque full-page, unrotated plate. zone in 960x540 pt. Sample before foreground."""
    import io
    x,y,w,h=zone
    if pic.rotation or min(x,y)<0 or min(w,h)<=0 or x+w>960 or y+h>540:raise ValueError('zone')
    with Image.open(io.BytesIO(pic.image.blob)) as im:
        if 'A' in im.getbands() and im.getchannel('A').getextrema()[0]<255:raise ValueError('composite alpha first')
        im=im.convert('RGB')
        values=[]
        for i in range(31):
            for j in range(17):
                u=pic.crop_left+(x+i*w/30)/960*(1-pic.crop_left-pic.crop_right)
                v=pic.crop_top+(y+j*h/16)/540*(1-pic.crop_top-pic.crop_bottom)
                values.append(luminance(im.getpixel((min(im.width-1,int(u*im.width)),min(im.height-1,int(v*im.height))))))
    for color in choices:
        t=luminance(bytes.fromhex(color))
        ratios=sorted((max(t,l)+.05)/(min(t,l)+.05) for l in values)
        if ratios[len(ratios)//20]>=minimum:return color
    raise ValueError('reposition type or revise plate')
