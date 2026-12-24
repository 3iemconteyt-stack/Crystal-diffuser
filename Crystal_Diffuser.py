import pygame
import math
import json
import pygame.freetype
pygame.init()
pygame.font.init()

if False:
    settings = {}
    settings["Grid"] = 2
    settings["border"] = border
    settings["grix"] = gridx
    settings["gridy"] = gridy
    settings["game height"] = 800
    with open("asset/settings.json", "w") as f:
        json.dump(settings, f, indent=3)
    
if True:
    with open("asset/settings.json", "r") as f:
        sfile = json.load(f)
    gridamount = sfile["Grid"]
    border = sfile["border"]
    gridx = sfile["grix"]
    gridy = sfile["gridy"]
    gamesize = sfile["game height"]

#window settings
#gamesize is the size of the window
#border is the size of the border separating the window's edge and the grid
gamesize = 800
border = 100
gridx = 10
gridy = 8

morph = (gridx/gridy)
screen_hight = gamesize
basescreenwidth = screen_hight*morph
screen_width = screen_hight*morph
screen = pygame.display.set_mode((screen_width+600, screen_hight))
pygame.display.set_caption("Crystal Diffuser")
clock = pygame.time.Clock()

#create and sets important variables
border = border/800*gamesize
ratiox = 75
sizex = int((screen_width-border*2*morph)/gridx)
sizey = int((screen_hight-border*2)/gridy)
font = pygame.freetype.Font("asset/Minecraftia.ttf",30)
gemtouched = (0,0,0)

#color setting 
#color1 & color 2 are the colors of the squares of the checkboard pattern
#fillcolor is the backround color
#highlight is the color of the square when hovering on a letter/number
color1 = (50,50,50)
color2 = (70,70,70)
color3 = (110,110,110)
fillcolor = (100,100,100)
highlight = (255,255,255)

#laser setting
#micro laser is the amount of sub laser when drawing the laser (basicly layers of lazer)
#loss rate is how much sub laser lose saturation per sub laser
#maxaddionalloss is the max amount of saturation the laser loses when glimmering
#losscyclerate is the speed at which the laser glimmers
#widthloss is how big are sublaser
#laserwidth is how big the original laser is
#laserspeed is the speed of the laser
#basecirclesize is the additional width the circles will have
microlaser = 6
lossrate = 4
maxadditionalloss = 3
losscyclerate = 3
widthloss = 5
baselaserwidth = 20
laserspeed = 6
basecirclesize = 10

#notes settings
bcirposx, bcirposy = 100, 200
csize = 30
crotation = 210
notex, notey = screen_width+275, 50
nx ,ny = 50, 400
nw ,nh = 200 , 300
crosscolor = (255,70,70)

#overlays
spacing = 100
switchsize = 20
switchx, switchy = (((sizex*gridx)+border*2)+(notex-((sizex*gridx)+border*2))/2)-spacing/2 , border-sizey/2


tools = [("hammertool.png","hammer"),("erasertool.png","eraser"),("movetool.png","move"),("crosstool.png","cross")]
toolsx, toolsy = ((sizex*gridx)+border*2)+40, 350


current_tool = "empty"
rotation = 0
currentshape = [(1,0,0),(9,0,0,),(3,1,0),(1,-1,0)]
shapeindex = 0
numberorder = []
for i in range(100):
    numberorder.append(str(i+1))
letterorder = "a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,v,w,x,y,z,!,?,&,#,$,/,:,<,>,*,A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U,V,W,X,Y,Z".split(",")
ldirection = "stop"
additionalloss = 0
Mnodes = []
ticks = 0
placedshapes = []
clicking = False

gridindex = 0
gridlist = []
gridamount = 2
shownotes = False
shouldredraw = False
lorigin = ()
notes = [("a","1",(0,1,0)),("a","1",(0,1,0)),("a","1",(0,1,0))]
notes = []
selectedcolor = 0
noting = False
nx = (nx+(sizex*gridx)+border*2)
ny = ny/800*gamesize
cirposy = ny + bcirposy
cirposx = nx + nw/2
note1 ,note2 = "a","11"
selectednote = False
mousevisible = True
crossedsquares = []




def getcolor(item):
    #transform a color described in (red,yellow,blue) into (r,g,b)
    match item:
        case (0,0,0)|0:
            color = (255,255,255)
        case (1,0,0)|1:
            color = (255,30,30)
        case (0,1,0)|3:
            color = (255,255,0)
        case (1,1,0)|2:
            color = (255,128,0)
        case (0,0,1)|5:
            color = (0,80,255)
        case (1,0,1)|6:
            color = (150,0,255)
        case (0,1,1)|4:
            color = (0,255,0)
        case (1,1,1)|7:
            color = (0,0,0)
    return color

def drawsquare(x,y,mode):
        #draws the square based on a set of coordinates and includes anything overlaping with said square
        if mode == "grid" or mode == "both":
            rectangle = pygame.Rect((x*sizex+border*morph),(y*sizey+border),(sizex),(sizey))
            if int(y)%2 == 1:
                if int(x)%2 == 1 :
                    squarecolor = color1
                else:
                    squarecolor = color2
            else:
                if int(x)%2 == 1 :
                    squarecolor = color2
                else:
                    squarecolor = color1
            pygame.draw.rect(screen,(squarecolor), rectangle)
        if mode == "shapes" or mode == "both":
            ccell = cords[(x,y)]
            if ccell != "void":
                drawtriangle(getcolor(ccell[1]),ccell[0],x,y)
        if (x,y) in crossedsquares:
            ccx, ccy = x*sizex+border*morph+sizex/2 , y*sizey+border+sizey/2
            drawpicture("asset/crosstool.png",ccx,ccy,15*4,15*4)

def drawgrid(mode):
    if mode == "grid":
        rectangle = pygame.Rect(border*morph-sizex,border-sizey,sizex*(gridx+2),sizey*(gridy+2))
        pygame.draw.rect(screen,(color3), rectangle)

    #repeats drawsquare() for the whole grid
    for x in range(gridx):
        for y in range (gridy):
            drawsquare(x,y,mode)

def drawtriangle(color, rotation, x, y):
    #draws a polygon based on state 1-4 triangle and 9 square
    x = x*sizex+border*morph
    y = y*sizey+border

    polyface = pygame.Surface((sizex, sizey), pygame.SRCALPHA)
    bcolor = color
    color = (color[0],color[1],color[2],128)
    thickness = 5
    match rotation :
        case 1:
            pygame.draw.polygon(polyface,color,( (0,0), (sizex-1,0) ,(sizex-1,sizey-1) ))
            pygame.draw.line(polyface, bcolor , (0,0), (sizex,sizey), thickness)
        case 2:
            pygame.draw.polygon(polyface,color,( (0,0), (sizex-1,0) ,(0, sizey-1) ))
            pygame.draw.line(polyface, bcolor , (sizex,0), (0,sizey), thickness)
        case 3:
            pygame.draw.polygon(polyface,color,( (0,0), (sizex-1,0+sizey-1) ,(0,sizey-1) ))
            pygame.draw.line(polyface, bcolor , (0,0), (sizex,sizey), thickness)
        case 4:
            pygame.draw.polygon(polyface,color,( (sizex-1,sizey-1), (0+sizex-1,0) ,(0, 0+sizey-1) ),)
            pygame.draw.line(polyface, bcolor , (sizex,0), (0,sizey), thickness)
        case 9:
            rectangle = pygame.Rect((0),(0),(sizex),(sizey))
            pygame.draw.rect(polyface,(color), rectangle)
    screen.blit(polyface, (x, y))

def drawshape(shape,x,y,real):
    #draws a shape and adds in to the grid if real == True
    global shouldredraw, notes
    outshape = []
    if checkshapecolision(shape,x,y):
        shapecolor = shape[0]
        for piece in shape[1:]:
            drawtriangle((getcolor(shapecolor)),piece[0],piece[1]+x,piece[2]+y)
            if real:
                cords[(piece[1]+x),(piece[2]+y)] = [piece[0],shapecolor]
                outshape.append([(piece[1]+x),(piece[2]+y)])
        if real:
            if gridindex == 0:
                notes = []
            shouldredraw = True

            #outshape = shape
            outshape.append(rotation)
            outshape.append(rotateshape(shape,-rotation))
            placedshapes.append(outshape)

def rotateshape(shape,rotation):
    #rotates a shape by rotation*90 degrees
    rotation = (rotation) % 4
    
    if rotation > 0:
        positive = 1
    else:
        positive = -1 
    outshape = [shape[0]]
    for piece in shape[1:]:
        for i in range(rotation):
            piece = [piece[0], piece[2]*positive*-1, piece[1]*positive]
            if piece[0] != 9:
                piece[0] += positive*-1
                if piece[0] > 4:
                    piece[0] -= 4
                if piece[0] < 1:
                    piece[0] += 4
        outshape.append(piece)
    return outshape

def checkshapecolision(shape,x,y):
    #checks if a whole shape is inbound or clipping in another shape
    legal = True
    for piece in shape[1:]:
        if piece[1]+x < gridx and piece[1]+x >= 0 and piece[2]+y < gridy and piece[2]+y >= 0:
            legal = legal
        else:
            legal = False
        for i in range(len(placedshapes)):
            if [piece[1]+x,piece[2]+y] in placedshapes[i]:
                legal = False
    return legal

def checkcursor():
    #returns if the mouse is inside the main grid and set mx and my to the mouse coordinate on the grid
    #mousepos to mouseposition (inside the grid, hovering letters or out of bound)
    #and mousecell to the cell the mouse is currently hovering
    global mx, my, mousepos, mousecell
    mousex, mousey = pygame.mouse.get_pos()
    mx = round(((mousex-border*morph)/sizex)-0.5)
    my = round(((mousey-border)/sizey)-0.5)

    cx = mx
    cy = my
    if cx < -1 or cx > gridx or cy < -1 or cy > gridy:
        mousepos = "out of bound"
    elif cx < gridx+1 and cx > -2 and cy < gridy+1 and cy > -2:
        if not (cx == -1 and  cy == -1) and not (cx == gridx and cy == -1) and not (cx == -1 and cy == gridy) and not (cx == gridx and cy == gridy):
            if not (cx > -1 and cy > -1 and cx < gridx and cy < gridy):
                mousepos = "extended grid"
            else:
                mousepos = "grid"
        else: 
            mousepos = "out of bound"

    if mousepos != "out of bound":
        mousecell = cords.get((cx,cy))

    if cx < 0 or cx > gridx-1 or cy < 0 or cy > gridy-1:
        return False
    else:
        return True

def drawletters():
    for i in range(gridx):
        drawtext(numberorder[i],0+i,-1,True,0,0)
        drawtext(letterorder[i+gridy],0+i,gridy,True,0,0)
    for i in range(gridy):
        drawtext(numberorder[i+gridx],gridx,0+i,True,0,0)
        drawtext(letterorder[i],-1,0+i,True,0,0)

def drawtext(text,x,y,grid,color,size):
    if Mnodes != []:
        tcolor = getcolor(Mnodes[-1][-1])
    else:
        tcolor = (200,200,200)
    if color == 0:
        color = tcolor
    if size == 0:
        size = int(sizex/1.875)
    if not grid:
        font.render_to(screen, (x, y), text, color, size= size, bgcolor= (0,0,0,0))
    if grid:
        text_width, text_height = get_textsize(text, size)
        font.render_to(screen, (int((x*sizex)+(border*morph)+(sizex/2)-(text_width/2)) , int((y*sizey)+border)+(sizey/2-text_height/2)), text, color, size=size)
        cords[(x,y)] = text
        cords[text] = (x,y)

def drawlaser():
    global additionalloss
    nodes = Mnodes
    laserwidth = int(sizex/(ratiox/baselaserwidth))
    circlesize = int(sizex/(ratiox/basecirclesize))
    c_loss = (lossrate+additionalloss) * (microlaser-2)
    for x in range(microlaser):
        for i in range(len(nodes)-1):

            nodex = nodes[i][0]
            nodey = nodes[i][1]
            b_nodex = nodes[i+1][0]
            b_nodey = nodes[i+1][1]
            l_color = getcolor(nodes[i][-1])
            #separe (r,g,b) into r g b
            col1, col2, col3 = l_color
            #sets the colors with lost saturation and all
            color = (min(255,max(0,int(per(col1,c_loss,2)))), min(255,max(0,int(per(col2,c_loss,2)))), min(255,max(0,int(per(col3,c_loss,2)))))



            point1 = ( int((nodex*sizex)+(border*morph)+sizex/2) , int((nodey*sizey)+border)+sizey/2 )

            point2 = ( int((b_nodex*sizex)+(border*morph)+sizex/2) , int((b_nodey*sizey)+border)+sizey/2 )

            pygame.draw.line(screen, color, point1, point2, max(0,laserwidth))

            if  cords[(nodex,nodey)][0] == 9 :

                fixed_dis = (point1[0]-point2[0],point1[1]-point2[1])
                fixed_point1 = (point1[0]-fixed_dis[0]/2,point1[1]-fixed_dis[1]/2)
                fixed_point2 = (point1[0]+fixed_dis[0]/2,point1[1]+fixed_dis[1]/2)
                pygame.draw.line(screen, color, fixed_point1, fixed_point2, max(0,laserwidth))

            motion = (b_nodex-nodex,b_nodey-nodey)
            motion2 = (nodex-nodes[i-1][0],nodey-nodes[i-1][1])
            if motion != motion2 :
                pygame.draw.circle(screen, color,point1, int(laserwidth/2)+circlesize, 0)
        laserwidth -= widthloss
        c_loss -= lossrate

def simulatelaser(main):
    global ldirection, Mnodes, lorigin, cords
    laserorigin = lorigin
    if main == True:
        nodes = Mnodes.copy()
        laserdir = ldirection
    else:
        lcell = cords[main]
        if main in numberorder[:gridx]:
            laserdir = [0,1]
        if main in numberorder[gridx:gridx+gridy]:
            laserdir = [-1,0]
        if main in letterorder[:gridy]:
            laserdir = [1,0]
        if main in letterorder[gridy:gridx+gridy]:
            laserdir = [0,-1]
        gemtouched = (0,0,0)
        l_color = (0,0,0)
        nextcell = (lcell[0]+laserdir[0],lcell[1]+laserdir[1])
        if cords[nextcell] != "void":
            l_color = cords[nextcell][-1]
        laserorigin = ((lcell[0],lcell[1],gemtouched),laserdir)
        nodes = [(lcell[0],lcell[1],gemtouched),(lcell[0]+laserdir[0],lcell[1]+laserdir[1],l_color)]
                   
    while laserdir != "stop":
    #if True:
        nodekey = (nodes[-1][0],nodes[-1][1])
        l_color = nodes[-1][-1]  
        ccell = cords[nodekey]
        if ccell in letterorder or ccell in numberorder:
            if laserdir != "stop":
                if gridindex == 0:
                    if main == True:
                        if not ((cords[(laserorigin[0][0],laserorigin[0][1])], ccell, l_color) in notes or (ccell,cords[(laserorigin[0][0],laserorigin[0][1])] , l_color) in notes):
                            notes.append((cords[(laserorigin[0][0],laserorigin[0][1])], ccell, l_color))
            laserdir = "stop"
            
        if laserdir != "stop": 
            #handle laser and edge colision
            if ccell[0] == 1 or ccell[0] == 3:
                laserdir = [laserdir[1],laserdir[0]]
            elif ccell[0] == 2 or ccell[0] == 4:
                laserdir = [laserdir[1]*-1,laserdir[0]*-1]

            #preshots color change
            nextcell = cords[(nodekey[0]+laserdir[0],nodekey[1]+laserdir[1])] 

            if nextcell != "void":
                if not (nextcell in letterorder or nextcell in numberorder):
                    nextnode = nextcell[-1]
                    #adds two color tuples together
                    l_color = ( min(nodes[-1][-1][0]+nextnode[0],1) , min(nodes[-1][-1][1]+nextnode[1],1) , min(nodes[-1][-1][2]+nextnode[2],1) )

            nodes.append((nodekey[0]+laserdir[0],nodekey[1]+laserdir[1],l_color))
        if main == True:
            Mnodes = nodes.copy()
            ldirection = laserdir
            break
    if main != True:
        return (cords[nodes[-1][0],nodes[-1][1]],nodes[-1][2])

def drawpicture(picture,x,y,sizex,sizey):
    str(picture)
    picture = pygame.image.load(picture)
    pic = pygame.transform.scale(picture,(sizex,sizey))
    screen.blit(pic,(x-sizex/2,y-sizey/2))

def erase(move):
    global shouldredraw, notes, shapeindex, current_tool, rotation
    if checkcursor():
        checkcursor()
        if mousecell != "void":
            shouldredraw = True
            if (mx,my) not in crossedsquares:
                if gridindex == 0:
                    notes = []
            
            for i in range(len(placedshapes)):
                if [mx,my] in placedshapes[i]:
                    currentshape =  placedshapes[i]

                    if move:
                        rotation = currentshape[-2]
                        shapeindex = shapes.index(currentshape[-1])
                        move = False
                        current_tool = "hammer"

                    for piece in currentshape[:-2]:
                        cords[tuple(piece)] = "void"
                    placedshapes.pop(i) 
                    break

        if (mx,my) in crossedsquares:
            crossedsquares.remove((mx,my))

def switchgrid(switch):
    global cords, placedshapes, gridindex, gridlist, Mnodes, notes, crossedsquares
    cords["group"] = placedshapes
    cords["nodes"] = Mnodes
    cords["notes"] = notes
    cords["cross"] = crossedsquares
    gridlist[gridindex] = cords
    gridindex = (gridindex+switch) % len(gridlist)
    cords = gridlist[gridindex]
    if len(cords) == 0:
        cords = {}
        for x in range (gridx):
            for y in range (gridx):
                cords[(x,y)] = "void"
        cords["group"] = []
        cords["nodes"] = []
        cords["notes"] = []
        cords["cross"] = []
    placedshapes = cords["group"]
    Mnodes = cords["nodes"]
    notes = cords["notes"]
    crossedsquares = cords["cross"]

def drawcircles():
    rectangle = pygame.Rect((nx),(ny),nw,nh)
    pygame.draw.rect(screen,(150,150,150), rectangle,0,20)
    pygame.draw.circle(screen, (0,0,0), (cirposx,cirposy), csize)


    pygame.draw.circle(screen, (255,255,255), (cirposx,cirposy), csize-7)
    
    for i in range(6):
        pygame.draw.circle(screen, (0,0,0), (cirposx+(sin(i*60+crotation)*csize*2.2),cirposy+(cos(i*60+crotation)*csize*2.2)), csize)
        pygame.draw.circle(screen, getcolor(i+1), (cirposx+(sin(i*60+crotation)*csize*2.2),cirposy+(cos(i*60+crotation)*csize*2.2)), csize-7)  

def sin(angle):
    return math.sin(math.radians(angle))

def cos(angle):
    return math.cos(math.radians(angle))

def per(a,b,mode):
    if mode == 1:
        return a*b/100
    if mode == 2:
        return a*(100-b)/100
    
def distance(point1, point2):
    x1, y1 = point1
    x2, y2 = point2
    return ((x1-x2)**2+(y1-y2)**2)**0.5

def get_textsize(text, size):
    textSurface = font.render(str(text), size= size)[0].convert_alpha()
    return textSurface.get_size()

def drawhints():
    global crossednote
    mousex, mousey = pygame.mouse.get_pos()
    rectangle = pygame.Rect((notex),(notey),(300),(700))
    pygame.draw.rect(screen,(150,150,150), rectangle,0,20)

    rectangle = pygame.Rect((notex),(notey),(300),(50))
    pygame.draw.rect(screen,(120,120,120), rectangle,0,4)

    rectangle = pygame.Rect((notex),(notey),(300),(700))
    pygame.draw.rect(screen,(70,70,70), rectangle,5,20,4,4)

    text_width, text_height = get_textsize("notes", 30)
    drawtext("Notes",notex-text_width/2+150,60,False,0,30)

    pygame.draw.circle(screen, (200,200,200), (notex+27.5,notey+27.5), 20)
    pygame.draw.line(screen, (170,170,170), (notex+27.5-10,notey+27.5-10), (notex+27.5+10,notey+27.5+10), 5)
    pygame.draw.line(screen, (170,170,170), (notex+27.5-10,notey+27.5+10), (notex+27.5+10,notey+27.5-10), 5)
    if gridindex != 0:
        text_width, text_height = get_textsize("+", 45)
        pygame.draw.circle(screen, (200,200,200), (notex+250+text_width/2,75+2.5), 20)
        drawtext("+",notex+250,75-text_height/2+2.5,False,(255,255,255),45)
    if noting:
        text_width, text_height = get_textsize("["+note1+","+note2+"]", 35)
        cp1 = (nx+nw/2-text_width/2) +get_textsize("["+note1,35)[0]-get_textsize(note1,35)[0]/2
        cp2 = (nx+nw/2-text_width/2) +get_textsize("["+note1+","+note2,35)[0]-get_textsize(note2,35)[0]/2
        pygame.draw.circle(screen, (200,200,200), (cp1,ny+30), 15)
        pygame.draw.circle(screen, (200,200,200), (cp2,ny+30), 15)
        drawtext("["+note1+","+note2+"]" ,nx+nw/2-text_width/2 ,ny+50 ,False,getcolor(selectedcolor),35)

        rectangle = pygame.Rect((nx+nw-40),(ny),(80),(50))
        pygame.draw.rect(screen,(150,150,150), rectangle,0,20)

        pygame.draw.circle(screen, (100,100,100), (nx+nw+15,ny+25),20)
        text_width, text_height = get_textsize("+", 45)
        drawtext("+",nx+nw+15-text_width/2,ny+25-text_height/2,False,(255,255,255),45)
    crossednote = 500
    for i in range(len(notes)):
        tcolor = (255,100,100)
        snote = simulatelaser(notes[i][0])
        if (notes[i][0],snote[0],tuple(snote[1])) == notes[i]:
            tcolor = (0,255,100)
        
        text_width, text_height = get_textsize("["+notes[i][0]+","+notes[i][1]+"]", 25)
        drawtext("["+notes[i][0]+","+notes[i][1]+"]" ,notex+20 ,notey+70+i*30 ,False,tcolor,25)
        pygame.draw.circle(screen, tcolor, ((notex+20+text_width+12), notey+70+(i*30)+(text_height/2)), 12)
        pygame.draw.circle(screen, getcolor(notes[i][2]), ((notex+20+text_width+12), notey+70+(i*30)+(text_height/2)), 12-3)
        if mousex >= notex+20 and mousex <=notex+20+text_width+24 and mousey >= notey+70+i*30 and mousey <= notey+70+i*30+text_height:
            pygame.draw.line(screen, (170,170,170), (notex+20-10,notey+70+i*30+text_height/2), (notex+20+text_width+34,notey+70+i*30+text_height/2), 3)
            crossednote = i

def getpicsize(picture):
    image = pygame.image.load(picture)
    return image.get_size()

def drawoverlay():
    #switch rendering
    pygame.draw.line(screen, (170,170,170), (switchx,switchy), (switchx+switchsize,switchy+switchsize), 10)
    pygame.draw.line(screen, (170,170,170), (switchx,switchy), (switchx+switchsize,switchy-switchsize), 10)
    pygame.draw.line(screen, (170,170,170), (switchx+spacing,switchy), (switchx-switchsize+spacing,switchy+switchsize), 10)
    pygame.draw.line(screen, (170,170,170), (switchx+spacing,switchy), (switchx-switchsize+spacing,switchy-switchsize), 10)
    text_width, text_height = get_textsize(str(gridindex),40)
    drawtext(str(gridindex),switchx+spacing/2-text_width/2,switchy-text_height/2,False,(50,50,50),40)

    #tool selection rendering
    for i in range(len(tools)):

        pic = "asset/"+tools[i][0]
        width, height  =getpicsize(pic)
        if current_tool != tools[i][1]:
            if tools[i][1] == "cross":
                drawpicture(pic,toolsx+i*80,toolsy,width*3,height*3)
            else:
                drawpicture(pic,toolsx+i*80,toolsy,width*4,height*4)
            
        drawpicture("asset/toolframe.png",toolsx+i*80,toolsy,20*4,20*4)


def render():
    global  gridindex, current_tool
    screen.fill(fillcolor)
    drawgrid("grid")
    drawlaser()
    checkcursor()
    if not noting:
        if current_tool == "hammer" and checkcursor:
            drawshape(rotateshape(currentshape,rotation),mx,my,False)
    drawgrid("shapes")
    if mousepos == "extended grid":
        drawtriangle(highlight,9,mx,my)
    drawletters()
    mousex, mousey = pygame.mouse.get_pos()
    if not noting:
        drawoverlay()
    if noting:
        drawcircles()
    
    drawhints()
    #tools
    if selectednote != False:
        text_width, text_height = get_textsize("["+note1+","+note2+"]", 35)
        cp1 = (nx+nw/2-text_width/2) +get_textsize("["+note1,35)[0]-get_textsize(note1,35)[0]/2
        cp2 = (nx+nw/2-text_width/2) +get_textsize("["+note1+","+note2,35)[0]-get_textsize(note2,35)[0]/2   
        if selectednote == 1:
            pygame.draw.line(screen, (170,170,170), (mousex,mousey), (cp1,ny+30), 2)
        if selectednote == 2:
            pygame.draw.line(screen, (170,170,170), (mousex,mousey), (cp2,ny+30), 2)


    if current_tool == "cross" and not noting:
        ccx, ccy = mx*sizex+border*morph+sizex/2 , my*sizey+border+sizey/2
        if checkcursor() :
            drawpicture("asset/crosstool.png",ccx,ccy,20*3,20*3)
        else:
            drawpicture("asset/crosstool.png",mousex,mousey,20*3,20*3)


    for i in range(len(tools)):
        if tools[i][1] == current_tool and tools[i][1] != "cross":
            pic = "asset/"+tools[i][0]
            width, height  =getpicsize(pic)
            drawpicture(pic,mousex,mousey,width*4,height*4)
    
    pygame.draw.circle(screen, (0,0,0), (mousex,mousey), 3)
    pygame.display.update()



for i in range(gridamount):
    gridlist.append({})
cords = {}
for x in range(gridx):
    for y in range(gridy):
        cords[(x,y)] = "void"
cords["group"] = []
cords["nodes"] = []
cords["notes"] = []
with open("asset/shapes.json", "r") as f:
    shapes = json.load(f)["basic"]
    currentshape = shapes[shapeindex]


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False 
        if event.type == pygame.KEYDOWN:
            key = event.key
            if key == pygame.K_SPACE:
                if current_tool == "hammer":
                    current_tool = "empty"
                else:
                    current_tool = "hammer"


            #rotates the current shape
            if key == pygame.K_RIGHT:
                rotation = (rotation+1) % 4
            if key == pygame.K_LEFT:
                rotation = (rotation-1) % 4
            if key == pygame.K_t:
                rotation = (rotation-1) % 4
            if key == pygame.K_r:
                rotation = (rotation+1) % 4

            #changes the current shape
            if key == pygame.K_UP:
                shapeindex = (shapeindex+1)%len(shapes)
            if key == pygame.K_DOWN:
                shapeindex = (shapeindex-1)%len(shapes)
            if key == pygame.K_a:
                shapeindex = (shapeindex-1)%len(shapes)
            if key == pygame.K_e:
                shapeindex = (shapeindex+1)%len(shapes)
            currentshape = shapes[shapeindex]
            if key == pygame.K_c:
                shownotes = not shownotes
            if key == pygame.K_f:
                switchgrid(-1)
            if key == pygame.K_g:
                switchgrid(1)
            if key == pygame.K_TAB:
                if current_tool == "eraser":
                    current_tool = "empty"
                else:
                    current_tool = "eraser"                

            if key == pygame.K_m:
                print(cords)
            if key  == pygame.K_LCTRL:
                if current_tool == "cross":
                    current_tool = "empty"
                else:
                    current_tool = "cross"
        if event.type == pygame.MOUSEBUTTONUP:
            checkcursor()
            mousex, mousey = pygame.mouse.get_pos()
            clicking = False
            if mousepos == "extended grid":
                if selectednote == 1:
                    if note2 != cords[mx,my]:
                        note1 = cords[mx,my]
                if selectednote == 2:
                    if note1 != cords[mx,my]:
                        note2 = cords[mx,my]                    
            selectednote = False
            if event.button == 1:
                if not noting:
                    if current_tool == "hammer":
                        if checkcursor():
                            drawshape(rotateshape(currentshape,rotation),mx,my,True)
                    if mousepos == "extended grid":
                        if mousecell in numberorder[:gridx]:
                            ldirection = [0,1]
                        if mousecell in numberorder[gridx:gridx+gridy]:
                            ldirection = [-1,0]
                        if mousecell in letterorder[:gridy]:
                            ldirection = [1,0]
                        if mousecell in letterorder[gridy:gridx+gridy]:
                            ldirection = [0,-1]
                        gemtouched = (0,0,0)
                        lcolor = (0,0,0)
                        nextcell = (mx+ldirection[0],my+ldirection[1])
                        if cords[nextcell] != "void":
                            lcolor = cords[nextcell][-1]
                        lorigin = ((mx,my,gemtouched),ldirection)
                        Mnodes = [(mx,my,gemtouched),(mx+ldirection[0],my+ldirection[1],lcolor)]     
                    if mousex > switchx-switchsize and mousey > switchy-switchsize and mousex < switchx+switchsize and mousey < switchy+switchsize:
                        switchgrid(-1)
                    if mousex > switchx-switchsize+spacing and mousey > switchy-switchsize and mousex < switchx+switchsize+spacing and mousey < switchy+switchsize:
                        switchgrid(1)
                    if mousex > toolsx-40 and mousey > toolsy-40 and mousex < toolsx+80*len(tools)+40 and mousey < toolsy+40:
                        toolselection = round(((mousex-toolsx)/80)-0.)

                        if current_tool == tools[toolselection][1]:
                            current_tool = "empty"
                        else:
                            current_tool = tools[toolselection][1]
                    if current_tool == "move":
                        erase(True)

                if noting:
                    for i in range(6):
                        if distance((cirposx+(sin(i*60+crotation)*csize*2.2),cirposy+(cos(i*60+crotation)*csize*2.2)),(mousex,mousey)) <= csize:
                            if selectedcolor == i+1:
                                selectedcolor = 7
                            else:
                                selectedcolor = i+1
                    if distance((cirposx,cirposy),(mousex,mousey)) <= csize:
                        if selectedcolor == 0:
                            selectedcolor = 7
                        else:
                            selectedcolor = 0 
                    if distance((nx+nw+15,ny+25),(mousex,mousey))<=20:
                        match getcolor(selectedcolor):
                            case (255,255,255):
                                ncolor = (0,0,0)
                            case (255,30,30):
                                ncolor = (1,0,0)
                            case (255,255,0):
                                ncolor = (0,1,0)
                            case (255,128,0):
                                ncolor = (1,1,0)
                            case (0,80,255):
                                ncolor = (0,0,1)
                            case (150,0,255):
                                ncolor = (1,0,1)
                            case (0,255,0):
                                ncolor = (0,1,1)
                            case (0,0,0):
                                ncolor = (1,1,1)
                        notes.append((note1,note2,ncolor))
                        noting = False  
                if crossednote <= len(notes):
                    notes.pop(crossednote)
                text_width, text_height = get_textsize("+", 45)
                if gridindex != 0:
                    if distance((notex+250+text_width/2,75+2.5),(mousex,mousey)) <= 45:
                        noting = not noting
                        if noting:
                            current_tool == "empty"
                if distance((notex+27.5,notey+27.5),(mousex,mousey)) <= 20:
                    notes= []

            #changes the current shape
            if not noting:
                if event.button == 3:
                    shapeindex  = (shapeindex-1)%len(shapes)
                if event.button == 2:
                    shapeindex  = (shapeindex+1)%len(shapes)
                currentshape = shapes[shapeindex]
                #rotates the current shape
                if event.button == 4:
                    rotation = (rotation+1) % 4
                if event.button == 5:
                    rotation = (rotation-1) % 4
        if event.type == pygame.MOUSEBUTTONDOWN:
            clicking = True
            mousex, mousey = pygame.mouse.get_pos()
            if noting:
                text_width, text_height = get_textsize("["+note1+","+note2+"]", 35)
                cp1 = (nx+nw/2-text_width/2) +get_textsize("["+note1,35)[0]-get_textsize(note1,35)[0]/2
                cp2 = (nx+nw/2-text_width/2) +get_textsize("["+note1+","+note2,35)[0]-get_textsize(note2,35)[0]/2   
                if distance((cp1,ny+30),(mousex,mousey)) <= 15:
                    selectednote = 1
                if distance((cp2,ny+30),(mousex,mousey)) <= 15:
                    selectednote = 2
    
    mousevisible = True
    ticks += 1
    if current_tool == "eraser" and clicking:
        erase(False)  
    if current_tool == "cross" and not noting and clicking:
        if checkcursor():
            if (mx,my) not in crossedsquares and cords.get((mx,my)) == "void":
                crossedsquares.append((mx,my))
    if current_tool != "empty":
        mousevisible = False
    if selectednote != False:
        mousevisible = False
    if mousevisible:
        pygame.mouse.set_visible(True)
    else:
        pygame.mouse.set_visible(False)
    if Mnodes != []:
        if ticks % laserspeed == 1:
            simulatelaser(True)
    if shouldredraw :
        if len(Mnodes) != 0:
            pastnodes = Mnodes
            shouldredraw = False
            lx = lorigin[0][0]
            ly = lorigin[0][1]
            ldirection = lorigin[1]
            nextcell = (lx+ldirection[0],ly+ldirection[1])
            lcolor = (0,0,0)
            if cords[nextcell] != "void":
                lcolor = cords[nextcell][-1]
            Mnodes = [(lx,ly,(0,0,0)),(lx+ldirection[0],ly+ldirection[1],lcolor)]
            while pastnodes[:len(Mnodes)] == Mnodes:
                simulatelaser(True)
                if ldirection == "stop":
                    break
            simulatelaser(True)

    if gridindex == 0:
        selectednote = False
        noting = False
    additionalloss = sin(ticks/losscyclerate)*maxadditionalloss+maxadditionalloss
    render()
pygame.quit()