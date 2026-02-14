import pygame
from constants import GREY, SCREEN_WIDTH,SCREEN_HEIGHT,FPS
class StartScreens:
  
   def StartGame(self,isdouble_ai=False):
        #set all the properties of the screen
        self.__screen = pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT))
        if isdouble_ai == True:
          return False,self.__screen
        #load all the buttons to be used for the start screens and scale the
        play_button_image = self.CreateImage('PlayButton.png',250,150)
        wp_button_image = self.CreateImage('wp.png',160,160)
        bp_button_image = self.CreateImage('bp.png',160,160)
        yes_button_image = self.CreateImage('YesButton.png',190,110)
        no_button_image = self.CreateImage('NoButton.png',190,110)
        depth_1_button_image = self.CreateImage('depth_1.png',190,110)
        depth_2_button_image = self.CreateImage('depth_2.png',190,110)
        depth_3_button_image = self.CreateImage('depth_3.png',190,110)
        depth_4_button_image = self.CreateImage('depth_4.png',190,110)
        self.__arial = pygame.font.SysFont('Arial',70)
        #img,y,x. play,yes,no,W,B
        self.__initial_button_images = [[play_button_image,130,400],[yes_button_image,50,400],[no_button_image,270,400],[wp_button_image,80,400],[bp_button_image,280,400],[depth_1_button_image,50,250],[depth_2_button_image,270,250],[depth_3_button_image,50,400],[depth_4_button_image,270,400]]
        self.__results = [] #AIChoice,AIDepth,ColourChoice
        pygame.display.set_caption('Chess')
        #run the initial screen with play button
        hasQuit = self.RunScreen(True,False,False,False,0)
        return hasQuit,self.__results,self.__screen
   
   #draws text to the screen
   def DrawText(self,text,x,y,font):
      text_image = font.render(text,True,(0,0,0))
      self.__screen.blit(text_image,(x,y))
   
   #loads and scales images
   def CreateImage(self,file_path,width,height):
      button_image = pygame.image.load(file_path).convert_alpha()
      button_image = pygame.transform.scale(button_image,(width,height))
      return button_image
   
   def CreateButton(self,index):
       button = self.__initial_button_images[index][0]
       button_x_pos = self.__initial_button_images[index][1]
       button_y_pos = self.__initial_button_images[index][2]
       self.__screen.blit(button,(button_x_pos,button_y_pos))
       button_Rect = button.get_rect()
       button_Rect.x = button_x_pos
       button_Rect.y = button_y_pos
       return button_Rect

   #this method I use recursively to display each start screen before the main game begins, one with a play button, next with the choice whether to play an AI, next with colour choice
   def RunScreen(self,isPlay,isAIChoice,isDepthChoice,isColourChoice,idx1,idx2=None,idx3=None,idx4=None):
        clock = pygame.time.Clock()
        self.__screen.fill(GREY)
        if isPlay == True:
          self.DrawText('Chess',50,50,self.__arial)
        elif isAIChoice == True:
          self.DrawText('Would you like',50,50,self.__arial)
          self.DrawText('to play an AI?',50,130,self.__arial)
        elif isDepthChoice == True:
          self.DrawText('Which difficulty',50,50,self.__arial)
          self.DrawText('would you like?',50,130,self.__arial)
        else:
          self.DrawText('What colour would',20,50,self.__arial)
          self.DrawText('you like to play as?',20,130,self.__arial)
        #loading and drawing to the screen one of the buttons, setting collision window
        button_1Rect= self.CreateButton(idx1)
        #if there is a second button then repeat the process
        if not idx2 is None:
          button_2Rect = self.CreateButton(idx2)
        if not idx3 is None:
          button_3Rect = self.CreateButton(idx3)
          button_4Rect = self.CreateButton(idx4)
        pygame.display.update()
        running = True
        hasQuit = False
        #welcome to chess screen, play button goes to next screen
        #text asking if you want to play an AI, yes or no buttons
        #on click next screen loads for which colour to choose
        #then run rest of program
        
        
        while running == True:
           for event in pygame.event.get():
               #has Quit
               if event.type == pygame.QUIT:
                   hasQuit = True
                   return hasQuit

               if event.type == pygame.MOUSEBUTTONDOWN:
                 x,y = pygame.mouse.get_pos()
                 #check if clicked button 1
                 if button_1Rect.collidepoint(x,y):
                   if isPlay == True:
                     # do AI choice after player
                     hasQuit = self.RunScreen(False,True,False,False,1,2) 
                     return hasQuit
                   if isAIChoice == True:
                     #add the user's selection to list
                     self.__results.append(True)
                     # do ai depth choice
                     hasQuit = self.RunScreen(False,False,True,False,5,6,7,8)
                     return hasQuit
                   if isColourChoice == True:
                     #add user's selection to list
                     self.__results.append('W')
                     running = hasQuit
                   if isDepthChoice == True:
                     self.__results.append(1)
                     hasQuit = self.RunScreen(False,False,False,True,3,4)
                     return hasQuit
                 #clicked second button if applicable
                 if not idx2 is None and button_2Rect.collidepoint(x,y):
                   if isAIChoice == True:
                     #add all results
                     self.__results.append(False)
                     self.__results.append(None)
                     #move on to colour choice since no ai depth choice needed
                     hasQuit = self.RunScreen(False,False,False,True,3,4)
                     return hasQuit
                   elif isColourChoice == True:
                     self.__results.append('B')
                     running = False 
                   elif isDepthChoice == True:
                     self.__results.append(2)
                     hasQuit = self.RunScreen(False,False,False,True,3,4)
                     return hasQuit
                 if not idx3 is None and button_3Rect.collidepoint(x,y):
                     self.__results.append(3)
                     hasQuit = self.RunScreen(False,False,False,True,3,4)
                     return hasQuit
                 if not idx4 is None and button_4Rect.collidepoint(x,y):
                     self.__results.append(4)
                     hasQuit = self.RunScreen(False,False,False,True,3,4)
                     return hasQuit
               

           clock.tick(FPS)
        #begin rest of game
        return False  
