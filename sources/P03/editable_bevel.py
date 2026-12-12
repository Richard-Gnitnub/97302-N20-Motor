"""Native FreeCAD parameter group controlling both P03 mating gears."""
from functools import lru_cache
import FreeCAD as App
import Part
from bevel_gears import make_bevel_pair

GEAR_OPTIONS = dict(pressure_angle_deg=20., addendum_factor=.75)

@lru_cache(maxsize=4)
def cached_pair(a,b,m,pa,width,ad,thinning,bores,flats):
    return make_bevel_pair(teeth_a=a,teeth_b=b,module=m,pressure_angle_deg=pa,
                           face_width=width,addendum_factor=ad,backlash=thinning,
                           bore_a=bores[0],bore_b=bores[1],flats=flats)

class BevelProxy:
    def __init__(self, which):
        self.which = which

    def execute(self, obj):
        c = obj.Parameters
        val = lambda name:getattr(c,name).Value
        pair = cached_pair(c.PinionTeeth,c.AxleTeeth,val('Module'),val('PressureAngle'),
                           val('FaceWidth'),c.AddendumFactor,val('ToothThinning'),
                           (val('PinionBore'),val('AxleBore')),
                           (val('PinionFlat'),val('AxleFlat')))
        placement = obj.Placement
        obj.Shape = (pair.pinion,pair.wheel)[self.which].copy()
        obj.Placement = placement

    def dumps(self):
        return self.which

    def loads(self, which):
        self.which = which

def editable_pair(doc,placed):
    c = doc.addObject('App::FeaturePython','BevelParameters')
    c.Label = 'Matched bevel pair · editable parameters'
    for kind,name,value in (
        ('Integer','PinionTeeth',15),('Integer','AxleTeeth',18),('Length','Module',.50),
        ('Angle','PressureAngle',GEAR_OPTIONS['pressure_angle_deg']),('Length','FaceWidth',1.75),
        ('Float','AddendumFactor',GEAR_OPTIONS['addendum_factor']),('Length','ToothThinning',.035),
        ('Length','PinionBore',3.12),('Length','AxleBore',2.08),('Length','PinionFlat',1.08),
        ('Length','AxleFlat',.79),
    ):
        c.addProperty('App::Property'+kind,name,'Matched bevel')
        setattr(c,name,value)
    gears=[]
    for i,(name,caption,s) in enumerate(zip(
            ('MotorBevel','AxleBevel'),('15T upright motor bevel','18T axle bevel'),placed)):
        obj = doc.addObject('Part::FeaturePython',name)
        obj.Label = caption
        obj.addProperty('App::PropertyLink','Parameters','Matched bevel')
        obj.Parameters = c
        obj.Shape = s
        obj.Proxy = BevelProxy(i)
        gears.append(obj)
    return c,gears
