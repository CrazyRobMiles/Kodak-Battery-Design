"""R7 geometry recipe, evaluated by Tiny-freecad or native FreeCAD.

Dimensions are source parameters; this module does not use Sketcher,
Spreadsheet, native expressions, or the unsupported chamfer operation.
Triangular face extrusions explicitly construct the measured bevels.
"""
import FreeCAD as App
from .csg import GeometryGraph


def build_geometry(parameters):
    doc=GeometryGraph(parameters)
    def ex(o,prop,expression): o.setExpression(prop,expression)
    def box(name,l,w,h,x='0 mm',y='0 mm',z='0 mm'):
        o=doc.addObject('Part::Box',name)
        for prop,e in [('Length',l),('Width',w),('Height',h),('Placement.Base.x',x),('Placement.Base.y',y),('Placement.Base.z',z)]: ex(o,prop,e)
        return o
    def cyl(name,r,h,x,y,z,axis='z'):
        o=doc.addObject('Part::Cylinder',name)
        if axis=='x': o.Placement.Rotation=App.Rotation(App.Vector(0,0,1),App.Vector(1,0,0))
        if axis=='y': o.Placement.Rotation=App.Rotation(App.Vector(0,0,1),App.Vector(0,1,0))
        for prop,e in [('Radius',r),('Height',h),('Placement.Base.x',x),('Placement.Base.y',y),('Placement.Base.z',z)]: ex(o,prop,e)
        return o
    def fuse(name,items):
        o=doc.addObject('Part::MultiFuse',name); o.Shapes=items; return o
    def cut(name,a,b):
        o=doc.addObject('Part::Cut',name); o.Base=a; o.Tool=b; return o
    def common(name,a,b):
        o=doc.addObject('Part::Common',name); o.Base=a; o.Tool=b; return o

    # Rounded cap envelope: native box union cylinder trimmed to quarter-circle corner.
    capz='(p.Height-p.CapHeight)/2'
    capy='(p.Width-p.CapWidth)/2'
    capx='p.Length-p.CapLength'
    capfull=box('CapEnvelope','p.CapLength','p.CapWidth','p.CapHeight',capx,capy,capz)
    corner=box('CapRearUpperCorner','p.CapRadius','p.CapWidth+2 mm','p.CapRadius','p.Length-p.CapRadius',f'{capy}-1 mm','(p.Height+p.CapHeight)/2-p.CapRadius')
    capbase=cut('CapWithoutCorner',capfull,corner)
    roundcyl=cyl('CapCornerRadius','p.CapRadius','p.CapWidth','p.Length-p.CapRadius',capy,'(p.Height+p.CapHeight)/2-p.CapRadius','y')
    roundclip=common('CapCornerQuarter',roundcyl,corner)
    cap=fuse('CurvedRearCap',[capbase,roundclip])
    outer=box('BodyEnvelope','p.Length-p.CapLength-p.NoseLength-p.FitGap','p.Width','p.Height-p.LidThickness','p.NoseLength+p.FitGap')
    rearwall=box('BodyRearWall','p.Wall','p.Width','p.Height-p.LidThickness','p.Length-p.CapLength-p.Wall')
    tray=fuse('BodyBeforeCavity',[outer,rearwall])
    cavity=box('CellControlCavity','p.Length-p.CapLength-p.Wall-p.NoseLength','p.Width-2*p.Wall','p.Height+1 mm','p.NoseLength','p.Wall','p.Floor')
    tray=cut('OpenTray',tray,cavity)
    dividerx='p.Length-p.CapLength-p.Wall-p.ElectronicsLength-p.DividerThickness'
    div=box('BayDivider','p.DividerThickness','p.Width-2*p.Wall','p.DividerHeight',dividerx,'p.Wall','p.Floor')
    wire=box('WirePassage','p.DividerThickness+2 mm','p.WireWidth','p.WireDepth+1 mm',dividerx+'-1 mm','(p.Width-p.WireWidth)/2','p.Floor+p.DividerHeight-p.WireDepth')
    div=cut('NotchedDivider',div,wire)
    frontaxis='p.IndentX+p.IndentDepth+p.IndentWeb+p.BossRadius+p.FitGap'
    rearaxis='p.Length-p.CapLength-p.TabLength-p.BossInset'
    axes=[(x,y) for x in [frontaxis,rearaxis] for y in ['p.TopViewLowerDepth+p.BossInset','p.Width-p.TopViewUpperDepth-p.BossInset']]
    boss=[cyl('Boss'+str(i),'p.BossRadius','p.Height-p.LidThickness-p.Floor',x,y,'p.Floor') for i,(x,y) in enumerate(axes)]
    tray=fuse('TrayWithBosses',[tray,div]+boss)
    holes=[cyl('Pilot'+str(i),'p.PilotDiameter/2','p.Height',x,y,'p.Floor') for i,(x,y) in enumerate(axes)]
    # Side screws secure nose spigot to tray. Hardware is omitted.
    nx='p.NoseLength+p.FlangeLength/2'
    for i,y in enumerate(['-1 mm','p.Width-p.Wall-1 mm']):
        holes.append(cyl('NoseSideClearance'+str(i),'p.ClearanceDiameter/2','p.Wall+2 mm',nx,y,'p.Height/2','y'))
    # End cap seat and central axle are only provisions for measured original hardware.
    holes.append(cyl('LockSeat','p.LockSeatDiameter/2','p.LockSeatDepth+1 mm','p.Length-p.LockSeatDepth','p.Width/2','p.Height/2','x'))
    holes.append(cyl('LockAxle','p.LockAxleDiameter/2','p.CapLength+2 mm','p.Length-p.CapLength-1 mm','p.Width/2','p.Height/2','x'))
    tray=cut('TrayBeforeTab',tray,fuse('TrayHoleTools',holes))
    # Fixed roof behind the shortened lid keeps the cap tab from trapping the lid.
    roof=box('FixedRoofUnderTab','p.TabLength','p.Width','p.LidThickness','p.Length-p.CapLength-p.TabLength','0 mm','p.Height-p.LidThickness')
    tab=box('CapProjectingTab','p.TabLength','p.TabWidth','p.TabThickness','p.Length-p.CapLength-p.TabLength','(p.Width-p.TabWidth)/2','p.Height')
    handle=fuse('HandleBlank',[cap,tab])
    receivers=[]; handleholes=[]; receiverholes=[]
    for i,side in enumerate(['-','+']):
        y='p.Width/2'+side+'p.TabHolePitch/2'; x='p.Length-p.CapLength-p.TabLength/2'
        receivers.append(cyl('HandleReceiver'+str(i),'p.BossRadius','p.ReceiverHeight',x,y,'p.Height-p.LidThickness-p.ReceiverHeight'))
        receiverholes.append(cyl('HandlePilotTool'+str(i),'p.HandlePilot/2','p.ReceiverHeight+p.LidThickness+1 mm',x,y,'p.Height-p.LidThickness-p.ReceiverHeight+0.8 mm'))
        handleholes.append(cyl('HandleClearanceTool'+str(i),'p.HandleClearance/2','p.TabThickness+2 mm',x,y,'p.Height-1 mm'))
        cone=doc.addObject('Part::Cone','HandleCountersink'+str(i))
        # 90-degree included countersink: diameter difference / 2 gives axial depth.
        for prop,e in [('Radius1','p.HandleClearance/2'),('Radius2','p.HandleHead/2'),('Height','(p.HandleHead-p.HandleClearance)/2'),('Placement.Base.x',x),('Placement.Base.y',y),('Placement.Base.z','p.Height+p.TabThickness-(p.HandleHead-p.HandleClearance)/2')]: ex(cone,prop,e)
        handleholes.append(cone)
    handleholes.extend([doc.getObject('LockSeat'),doc.getObject('LockAxle')])
    handle=cut('Handle',handle,fuse('HandleHoleTools',handleholes)); handle.Label='Separate handle / two 90-degree countersunk tab holes'
    tray=fuse('TrayWithReceivers',[tray,roof]+receivers)
    tray=cut('TrayCore',tray,fuse('ReceiverPilotTools',receiverholes))



    lid=box('LidPlate','p.Length-p.CapLength-p.TabLength-p.NoseLength-2*p.FitGap','p.Width','p.LidThickness','p.NoseLength+p.FitGap','0 mm','p.Height-p.LidThickness')
    longstart='p.IndentX+p.IndentDepth+p.IndentWeb+2*p.BossRadius+2*p.FitGap'
    longlength='p.Length-p.CapLength-p.TabLength-p.BossInset-p.BossRadius-p.FitGap-('+longstart+')'
    tongues=[]
    for i,y in enumerate(['p.TopViewLowerDepth+p.Wall+p.FitGap','p.Width-p.TopViewUpperDepth-p.Wall-p.FitGap-p.TongueWall']):
        tongues.append(box('SideTongue'+str(i),longlength,'p.TongueWall','p.TongueDepth',longstart,y,'p.Height-p.LidThickness-p.TongueDepth'))
    # A 2 mm-deep indent would break through the old 1.5 mm lid.
    # Add a local underside backing pad so the groove retains IndentWeb material.
    backing=box('IndentBacking','2*p.IndentDepth+2*p.IndentWeb','p.IndentLength+2*p.IndentWeb','p.IndentDepth+p.IndentWeb','p.IndentX-p.IndentDepth-p.IndentWeb','(p.Width-p.IndentLength)/2-p.IndentWeb','p.Height-p.IndentDepth-p.IndentWeb')
    lid=fuse('BackedLid',[lid,backing]+tongues)
    groove=cyl('HalfCylinderIndentTool','p.IndentDepth','p.IndentLength','p.IndentX','(p.Width-p.IndentLength)/2','p.Height','y')
    lid=cut('IndentedLid',lid,groove)
    lidholes=[]
    for i,(x,y) in enumerate(axes):
        lidholes.append(cyl('LidHole'+str(i),'p.ClearanceDiameter/2','p.LidThickness+2 mm',x,y,'p.Height-p.LidThickness-1 mm'))
        lidholes.append(cyl('LidHead'+str(i),'p.HeadDiameter/2','p.HeadDepth+1 mm',x,y,'p.Height-p.HeadDepth'))
    lid=cut('LidCore',lid,fuse('LidHoleTools',lidholes)); lid.Label='Removable lid / 2 mm-deep half-cylinder indent'

    nose=box('NoseBlank','p.NoseLength','p.Width','p.Height')
    flange=box('NoseMountSpigot','p.FlangeLength','p.Width-2*p.Wall-2*p.FitGap','p.Height-p.LidThickness-p.Floor-2*p.FitGap','p.NoseLength','p.Wall+p.FitGap','p.Floor+p.FitGap')
    nose=fuse('NoseWithSpigot',[nose,flange])
    slots=[]
    for i in range(5):
        slots.append(box('NarrowContactSlot'+str(i+1),'p.SlotLength+1 mm','p.SlotWidth','p.SlotDepth+1 mm','-1 mm',f'p.FirstSmallSlotEdge+{i}*(p.FifthSmallSlotEdge-p.FirstSmallSlotEdge)/4','p.Height-p.SlotDepth'))
    slots.append(box('WideKeyOpening','p.SlotLength+1 mm','p.KeyWidth','p.SlotDepth+1 mm','-1 mm','p.KeyEdgeOffset','p.Height-p.SlotDepth'))
    for i,y in enumerate(['p.Wall+p.FitGap-1 mm','p.Width-p.Wall-p.FitGap-4 mm']):
        slots.append(cyl('SpigotPilot'+str(i),'p.PilotDiameter/2','5 mm',nx,y,'p.Height/2','y'))
    nose=cut('ContactNoseCore',nose,fuse('NoseTools',slots)); nose.Label='Top-opening contact slots + key / NO metal terminals'
    # Native triangular sketch/extrusion cutters avoid fragile edge-index references.
    def triangle_prism(name,rotation,xyz,direction,length,legA='p.EndEdgeBevel',legB='p.EndEdgeBevel'):
        return doc.triangle(name,rotation,xyz,direction,length,legA,legB)
    bevels=[]
    yz=App.Rotation(App.Vector(1,1,1),120)
    # Both measured slopes descend from the broad top face; they occupy opposite Y edges.
    nearrot=App.Rotation(App.Vector(1,0,0),270).multiply(yz)
    farrot=App.Rotation(App.Vector(1,0,0),180).multiply(yz)
    longlen='p.Length-p.CapLength+1 mm'
    bevels.append(triangle_prism('NearMeasuredBevel',nearrot,['-1 mm','0 mm','p.Height'],App.Vector(1,0,0),longlen,'p.BevelZHeight','p.TopViewLowerDepth'))
    bevels.append(triangle_prism('FarMeasuredBevel',farrot,['-1 mm','p.Width','p.Height'],App.Vector(1,0,0),longlen,'p.TopViewUpperDepth','p.BevelZHeight'))
    # Retain small provisional underside and exposed end bevels separately.
    for i,(y,ang) in enumerate([('0 mm',0),('p.Width',90)]):
        bevels.append(triangle_prism('UnderBevel'+str(i),App.Rotation(App.Vector(1,0,0),ang).multiply(yz),['-1 mm',y,'0 mm'],App.Vector(1,0,0),longlen))
    for i,angle in enumerate([90,-90]):
        bevels.append(triangle_prism('FrontAcrossBevel'+str(i),App.Rotation(App.Vector(1,0,0),angle),['0 mm','-1 mm','0 mm' if i==0 else 'p.Height'],App.Vector(0,1,0),'p.Width+2 mm'))
    for i,angle in enumerate([0,180]):
        bevels.append(triangle_prism('FrontUprightBevel'+str(i),App.Rotation(App.Vector(1,0,0),angle),['0 mm','0 mm' if i==0 else 'p.Width','-1 mm'],App.Vector(0,0,1),'p.Height+2 mm'))
    # Offset the inner bevels inward to preserve stock behind the outer sloped faces.
    inner=[]; spigottools=[]
    for prefix,offset,target in [('Inner','p.Wall',inner),('Spigot','p.Wall+p.FitGap',spigottools)]:
        target.append(triangle_prism(prefix+'Near',nearrot,['p.NoseLength',offset,'p.Height'],App.Vector(1,0,0),'p.Length-p.CapLength-p.NoseLength','p.BevelZHeight','p.TopViewLowerDepth'))
        target.append(triangle_prism(prefix+'Far',farrot,['p.NoseLength','p.Width-('+offset+')','p.Height'],App.Vector(1,0,0),'p.Length-p.CapLength-p.NoseLength','p.TopViewUpperDepth','p.BevelZHeight'))
    innerTools=fuse('InnerSlopeTools',inner)
    oldcavity=doc.getObject('CellControlCavity')
    newcavity=cut('SlopedInnerCavity',oldcavity,innerTools)
    doc.getObject('OpenTray').Tool=newcavity
    # The mating nose spigot follows the reinforced inner profile with additional clearance.
    newspigot=cut('SlopedNoseSpigot',flange,fuse('SpigotSlopeTools',spigottools))
    doc.getObject('NoseWithSpigot').Shapes=[doc.getObject('NoseBlank'),newspigot]
    beveltool=fuse('ExternalBodyChamferTools',bevels)
    tray=cut('TrayBeveled',tray,beveltool)
    bodyclip=box('SegmentHandleClearance','p.Length-p.CapLength-p.FitGap+1 mm','p.Width+2 mm','p.Height+2 mm','-1 mm','-1 mm','-1 mm')
    tray=common('Tray',tray,bodyclip); tray.Label='Battery segment / sloped walls / handle receiver pilots'
    lid=cut('Lid',lid,beveltool); lid.Label='Chamfered removable lid / 2 mm half-cylinder indent'
    nose=cut('ContactNose',nose,beveltool); nose.Label='Chamfered top-slot nose / wide opening on near side'


    parts = {}
    for name in ['Tray','Lid','ContactNose','Handle']:
        shape = doc.getObject(name).Shape
        solids = [s for s in shape.Solids if s.Volume > 1e-9]
        # Coplanar mesh Booleans can report floating-point, zero-volume debris.
        # Only remove components below one billionth of a cubic millimetre.
        if len(solids) == 1:
            shape = solids[0]
        parts[name] = shape
    return parts
