from time import sleep
from win32gui import GetForegroundWindow, GetWindowText
from mss.windows import MSS as mss
from ctypes import windll
import PySimpleGUI as sg
from tkinter.colorchooser import askcolor
import pyMeow as pm
import GetOutline
import PrintOutline
import CursorSnap

def CheckTarget(area,Npixels,xloc):
	IsValid=True
	Signature=0
	if (Npixels>0):
		Signature=area/Npixels
	if (Signature<5 or area<100 or max(xloc)-min(xloc)<10): #eliminate useless things from being aimed at
		IsValid=False
	return (IsValid)


		
def Main(key,xbbox,ybbox,FPS):
	sct = mss()
	mon=sct.monitors #gets monitor size, so the center can be found
	pm.overlay_init(fps=FPS,title='DivertiAimbot')
	Color = (220, 50, 220)
	HideKey = 0x2D
	ShowGui=True
	while pm.overlay_loop() : # infinite loop
		values = window.read(timeout=0,timeout_key=0, close=False)
		values2 = window2.read(timeout=0,timeout_key=0, close=False)
		event =  window2.read(timeout=0,timeout_key=0, close=False)
		if event[0] =='Color picker' :
			Color = askcolor(title="Color detection")
			if Color==(None,None):
				Color = (220, 50, 220)
			else:
				Color= (Color[0][0],Color[0][1],Color[0][2])
		FPS=values[1][8]
		alpha=1-(values[1][7]/100)
		window.set_alpha(alpha)
		window2.set_alpha(alpha)
		OnlyClick=values[1][2]
		advanced_settings=values[1][13]
		ScreenID = values2[1][1]
		FOV=values[1][6]
		showoverlay=values[1][9]
		showText=values[1][10]
		showFOV=values[1][11]
		showOutlines=values[1][12]
		speedX=values[1][4]/10
		speedY=values[1][5]/10
		Toggled=values[1][0]
		SniperMode=values[1][1]
		Triggerbot=values[1][3]
		Tolerance = values2[1][0]
		AimJitter = values2[1][2]
		Bodyshots=values2[1][3]
		Headshots=values2[1][4]
		Feet=values2[1][5]
		width, height = mon[ScreenID]['width'], mon[ScreenID]['height']
		x, y = width // 2, height // 2
		bbox={'width':int(xbbox*2),'left':int(mon[ScreenID]['width']/2-xbbox),'height':int(ybbox*2),'top':int(mon[ScreenID]['height']/2-ybbox)}
		if SniperMode:
			key=0x02
		else:
			key=0x01
		if advanced_settings and ShowGui==True:
			window2.un_hide()
		else:
			window2.hide()
		if windll.user32.GetKeyState(HideKey)>1:
			ShowGui=not ShowGui
			if ShowGui==True:
				window.un_hide()
			else:
				window.hide()
			sleep(0.1)
	
		if GetWindowText (GetForegroundWindow())=='Overwatch':
			(xloc,yloc,OutlineFound,area,Npixels)=GetOutline.GetOutline(bbox, Color,Tolerance) # calls GetOutline
			(IsValid)=CheckTarget(area,Npixels,xloc)
			PrintOutline.PrintOutline(xloc,yloc,FOV,showFOV,showOutlines,showoverlay,showText,x,y,IsValid)
			if IsValid:
				if OnlyClick==True and windll.user32.GetKeyState(key)>1:
					CursorSnap.CursorSnap(xloc,yloc,bbox,speedX,speedY,Toggled,FOV,Triggerbot,AimJitter,Bodyshots,Headshots,Feet)
				if OnlyClick==False:
					CursorSnap.CursorSnap(xloc,yloc,bbox,speedX,speedY,Toggled,FOV,Triggerbot,AimJitter,Bodyshots,Headshots,Feet)
			else:
				if Triggerbot==True:
					windll.user32.mouse_event(4,0 ,0, 0, 0)
					
		#sleep(1/FPS)

                

if __name__ == "__main__":
	key = 0x01 # key
	sniper=False
	xbbox = 80
	ybbox = 80
	FPS=999
	speedX=50
	speedY=50
	Toggled=True
	MainExecuted=False
	sg.theme('DarkGrey14')  # please make your windows colorful

	layout = [[sg.Text('Overwatch colour aimbot by Divertisseur',font=('Montserrat', 14))],
			[sg.Text('Press insert to hide/show GUI',font=('Montserrat', 9))],
          	 [sg.Checkbox('Aimbot On/Off', default=False, enable_events=True, font=('Montserrat', 10))],
			 [sg.Checkbox('Sniper mode (uses rightclick)', default=False, enable_events=True, font=('Montserrat', 10))],
			 [sg.Checkbox('Only while clicking (disable it if triggerbot is enabled)', default=True, enable_events=True, font=('Montserrat', 10))],
			 [sg.Checkbox('Triggerbot (experimental)', default=False, enable_events=True, font=('Montserrat', 10))],
			 [sg.Text("AimAssist speed X :",font=('Montserrat', 12))],
          	 [sg.Slider(range=(10,80), default_value=60, enable_events=True,  size=(40,15), orientation='horizontal')],
			[sg.Text("AimAssist speed Y :",font=('Montserrat', 12))],
          	 [sg.Slider(range=(10,80), default_value=60, enable_events=True,  size=(40,15), orientation='horizontal')],
			[sg.Text("FOV :",font=('Montserrat', 12))],
          	 [sg.Slider(range=(1,90), default_value=90, enable_events=True,  size=(40,15), orientation='horizontal')],
			 [sg.Text("GUI transparency :",font=('Montserrat', 12))],
          	 [sg.Slider(range=(0,50), default_value=20, enable_events=True,  size=(40,15), orientation='horizontal')],
		  [sg.Text("FPS :",font=('Montserrat', 12))],
		  [sg.Spin([i for i in range(1,1000)], initial_value=999, enable_events=True), sg.Text('FPS',font=('Montserrat', 10))],
			[sg.Text("Visuals :",font=('Montserrat', 12))],
			[sg.Checkbox('Show box overlay', default=True, enable_events=True, font=('Montserrat', 10))],
			[sg.Checkbox('Show texts', default=True, enable_events=True, font=('Montserrat', 10))],
			[sg.Checkbox('Show FOV circle', default=True, enable_events=True, font=('Montserrat', 10))],
			[sg.Checkbox('Show Outlines', default=False, enable_events=True, font=('Montserrat', 10))],
			[sg.Checkbox('Show advanced settings', default=False, enable_events=True, font=('Montserrat', 10))],
		  ]
	layout2 = [[sg.Text('Advanced settings :',font=('Montserrat', 14))],
	[sg.Text("Color detection (magenta recommended) :",font=('Montserrat', 12))],
	[sg.Button(button_text="Color picker",enable_events=True,button_color="black")],
	[sg.Text("Color tolerance :",font=('Montserrat', 12))],
    [sg.Slider(range=(1,100), default_value=48, enable_events=True,  size=(40,15), orientation='horizontal')],
	[sg.Text("Screen ID (change this if you use more than one screen) :",font=('Montserrat', 12))],
	[sg.Spin([i for i in range(0,10)], initial_value=0, enable_events=True)],
	[sg.Text("Aim jitter (adds random movements) :",font=('Montserrat', 12))],
    [sg.Slider(range=(0,50), default_value=0, enable_events=True,  size=(40,15), orientation='horizontal')],
	[sg.Text("Aim preference : ",font=('Montserrat', 12))],
	 [sg.Radio('Bodyshots', "RADIO3", default=True,enable_events=True, font=('Montserrat', 10)),
    sg.Radio('Headshots', "RADIO3", default=False, enable_events=True, font=('Montserrat', 10)),
	sg.Radio('Feet', "RADIO3", default=False, enable_events=True, font=('Montserrat', 10))],]
		  
		  

	window = sg.Window('DivertiAimbot', layout,no_titlebar=True,grab_anywhere=True,keep_on_top=True,alpha_channel=.97)
	window2 = sg.Window('Advanced settings', layout2,no_titlebar=True,grab_anywhere=True,keep_on_top=True,alpha_channel=.97)
	print("Aimbot v1.1 by Divertisseur")
	Main(key,xbbox,ybbox,FPS=FPS)
	

			


	