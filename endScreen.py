import pygame
import time
from constants import GREY,FPS
from datetime import datetime
class EndScreen:
   def __init__(self,isCheckmate,isDraw,screen,chess_move_list,boardManager):
     self.__isCheckmate = isCheckmate
     self.__isDraw = isDraw
     self.__screen = screen
     self.__arial = pygame.font.SysFont('Arial',60)
     self.__gameOverText = pygame.font.SysFont('Arial',40)
     self.__file_choice_font = pygame.font.SysFont('Arial',30)
     self.__move_list = chess_move_list
     self.__boardManager = boardManager
     #final board state
     self.__Board = self.__boardManager.GetBoard()
     self.__clock = pygame.time.Clock()
     
   def EndGame(self,winner_colour,loser_colour):
     #short time delay here so player can see the final move that was played to result in the game ending
     time.sleep(1)
     winner_colour = self.GetColourFromColourCharacter(winner_colour)
     loser_colour = self.GetColourFromColourCharacter(loser_colour)
     self.__screen.fill(GREY)
     self.DrawText('Game Over!',80,50,self.__arial)
     if self.__isCheckmate == True:
        self.DrawText(f'{winner_colour} won by Checkmate!',50,200,self.__gameOverText)
     elif self.__isDraw == True:
        self.DrawText('Draw!',50,200,self.__arial)
     else:
        self.DrawText(f'{loser_colour} has resigned!',50,200,self.__arial)
     #display all the text and create all the end screen buttons   
     self.DrawText(f'Would you like the final board state',35,300,self.__file_choice_font)
     self.DrawText(f'and move list saved to a text file?',35,350,self.__file_choice_font) 
     file_yes_button_image = pygame.image.load('YesButton.png').convert_alpha()
     file_yes_button_image = pygame.transform.scale(file_yes_button_image,(190,110))
     self.__screen.blit(file_yes_button_image,(50,450))
     file_yes_rect = file_yes_button_image.get_rect()
     file_yes_rect.x = 50
     file_yes_rect.y = 450
     file_no_button_image = pygame.image.load('NoButton.png').convert_alpha()
     file_no_button_image = pygame.transform.scale(file_no_button_image,(190,110))
     self.__screen.blit(file_no_button_image,(270,450))
     file_no_rect = file_no_button_image.get_rect()
     file_no_rect.x = 270
     file_no_rect.y = 450
     pygame.display.update()
     running = True
     #check for all the user input on the final screen
     while running == True:
        for event in pygame.event.get():
          if event.type == pygame.QUIT:
            #if player clicked quit button I take this as equivalent to selecting no for saving to a file.
            running = False
          if event.type == pygame.MOUSEBUTTONDOWN:
            x,y = pygame.mouse.get_pos()
            if file_yes_rect.collidepoint(x,y):
              #save to this file path
              current_time = datetime.today().strftime('%Y-%m-%d-%H-%M-%S')
              file_path = f'chess_results_{current_time}.txt'
              with open(file_path,'w') as file:
                #write the entire board state to the file
                for row in self.__Board:
                  line = ''
                  for piece in row:
                    if piece is None:
                        line += '-  '
                    else:
                       line += str(piece)
                       line += ' '
                  #write each line at a time
                  file.write(f'{line}\n')
                file.write(f'\n')
                if self.__isCheckmate == True:
                    file.write(f'{winner_colour} has won by Checkmate!\n')
                elif self.__isDraw == True:
                    file.write('The players have drawn!\n')
                else:
                    file.write(f'{loser_colour} has resigned!\n')
                file.write(f'\n')
                #count here is the move number as per convention ie 
                #1. d4  
                #1.d5
                #...
                count = 1
                for index in range(len(self.__move_list)):
                  move = self.__move_list[index]
                  #write the move to the line
                  file.write(f'{count}. {move}\n')
                  #line here ensures that it gives correct number for each move
                  if (index+1) % 2 == 0:
                    count+=1
                  
              self.__screen.fill(GREY)
              self.DrawText(f'Saved',40,200,self.__arial)
              self.DrawText(f'successfully',40,250,self.__arial)
              pygame.display.update()
              #another short delay here so user can see final output of saved successfully
              time.sleep(1)
              running = False
            #if click no then just exit
            elif file_no_rect.collidepoint(x,y):
              running = False
        self.__clock.tick(FPS)
            
   #draws specified text in specified font at an (x,y) 
   def DrawText(self,text,x,y,font):
      text_image = font.render(text,True,(0,0,0))
      self.__screen.blit(text_image,(x,y))

   def GetColourFromColourCharacter(self,character):
       if character == 'B':
           return 'Black'
       else:
           return 'White'
