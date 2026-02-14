import pygame
from queen import Queen
from rook import Rook
from bishop import Bishop
from knight import Knight
from constants import LIGHT_BLUE, SQUARE_SIZE,BROWN,RANKS,FILES,LIGHT_GREY,SCREEN_WIDTH,SCREEN_HEIGHT,WHITE,FPS,SQUARE_SIZE
from chessMoveNotation import ChessMoveNotation
#this class handles everything to do with the user interface
class UserInterface:
    def __init__(self,screen,boardManager,managePlayers,isAI,initialiseBoard):
        self.__screen = screen
        self.__offset = 5
        self.__boardManager = boardManager
        self.__Board = self.__boardManager.GetBoard()
        #board is empty here.
        self.__managePlayers = managePlayers
        self.__player_one_colour = self.__managePlayers.GetPlayerOneColour()
        self.__isAI = isAI
        self.__clock = pygame.time.Clock()
        self.__arial = pygame.font.SysFont('Arial',50)
        self.__promote_font = pygame.font.SysFont('Arial',30)
        self.__piece_images = []
        self.__button_images = []
        self.__square_highlight_image = []
        self.__initialiseBoard = initialiseBoard
    #retrieves clock
    def GetClock(self):
        return self.__clock

    #runs get images now that the board has been created with pieces, necessary for GetImages
    def RunGetImages(self,StartState=None):
        self.__piece_images,self.__button_images,self.__square_highlight_image = self.GetImages(StartState)
    
    #Draws any specified image to the screen at an (x,y)
    def DrawImage(self,img,x,y):
      self.__screen.blit(img,(x,y))
    
    #Draws text to the screen with a font at an (x,y)
    def DrawText(self,text,font,x,y):
        image = font.render(text,True,(0,0,0))
        self.__screen.blit(image,(x,y))

    #this is used for drawing the board, reversing the rows and cols as necessary if playing Black and is needed.
    def CheckForFlipBoard(self,isAI,current_colour):
        #if 2 player need to flip the board
        if isAI==False and current_colour == 'B':
           self.__boardManager.flipBoard()
        #if playing AI board must be constant but since it's default in white position must flip if player is playing as Black
        if isAI==True and self.__player_one_colour == 'B':
           self.__boardManager.flipBoard()

    #This method draws the board
    def DrawBoard(self,isAI,current_colour):
      #flips board if necessary
      self.CheckForFlipBoard(isAI,current_colour)
      #easier to fill it with brown then add alternating white squares rather than just add all the different squares
      self.__screen.fill(BROWN)
      for row in range(RANKS):
        for col in range(row%2,8,2):
          #row %2 since has to be alternating squares, so it skips one each time
          #draws the square
          pygame.draw.rect(self.__screen,WHITE,pygame.Rect(col*SQUARE_SIZE,row*SQUARE_SIZE,SQUARE_SIZE,SQUARE_SIZE))
      pygame.draw.rect(self.__screen,LIGHT_GREY,pygame.Rect(0,SCREEN_WIDTH,SCREEN_WIDTH,SCREEN_HEIGHT-SCREEN_WIDTH))
      self.DrawPieces()
      self.DrawButtons()
      pygame.display.update()
      #need to undo previous flip if necessary so it's oriented with white at end
      self.CheckForFlipBoard(isAI,current_colour)

    #this method draws the pieces on the board
    def DrawPieces(self):
      for row in range(RANKS):
         for col in range(FILES):
          if self.__Board[row][col] != None:
             piece = self.__Board[row][col]
             #for every piece on the board, loops through piece images to find it's corresponding image
             for index in range(len(self.__piece_images)):
                  for item in range(len(self.__piece_images[index])):
                     if str(piece) == str(self.__piece_images[index][item]):
                         #found the image
                         piece_index = index
             #now draw that piece to the screen
             self.__screen.blit(self.__piece_images[piece_index][0],(col*(SQUARE_SIZE),row*(SQUARE_SIZE)))

    #draws buttons to the screen 
    def DrawButtons(self):
      #resign button
      self.__screen.blit(self.__button_images[0],(0,540))
      #draw button
      self.__screen.blit(self.__button_images[1],(200,540))

    #this method, when clicking the draw button draws the draw window with accept, reject buttons
    def CreateDrawWindow(self):
      pygame.draw.rect(self.__screen,LIGHT_BLUE,pygame.Rect(100,200,312,200))
      #yes on draw offer button
      self.__screen.blit(self.__button_images[2],(130,300))
      #no on draw offer button
      self.__screen.blit(self.__button_images[3],(260,300))
      self.DrawText('Draw?',self.__arial,110,215)

    #re-draws the board if user clicks reject button
    def DestroyDrawWindow(self,current_colour):
      self.DrawBoard(False,current_colour)
    
    #draws the board once a move has been made
    def PlayMove(self,current_colour):
      if current_colour == 'B':
        self.DrawBoard(self.__isAI,'W')
      else:
        self.DrawBoard(self.__isAI,'B')
      pygame.display.update()   
    
    #Loads and scales each image
    def CreateImage(self,file_path,width,height,isButton,button_images=None):
       image = pygame.image.load(file_path).convert_alpha()
       image = pygame.transform.scale(image,(width,height))
       if isButton == True:
          button_images.append(image)
          return button_images
       return image
    
    #reverses the rows and columns if necessary, since the board is oriented for white by default then must translate user click to what it would be if it were oriented for black
    def CheckForInvertRanksAndFiles(self,row,col,current_colour):
        if current_colour == 'B':
           row = 7-row
           col = 7-col
        return row,col

    #Loads all the images into lists
    def GetImages(self,StartState=None):
       piece_images = []
       button_images = []
       if not StartState is None:
          for index in range(len(self.__Board)):
             for item in range(len(self.__Board[index])):
                 if not self.__Board[index][item] is None:
                     self.__boardManager.RemoveFromList(self.__Board[index][item])
          self.__initialiseBoard.CreateBoard()
       StartBoardState = self.__initialiseBoard.GetBoard()
       for row in StartBoardState:
          for location in row:
             if location != None:
                #I get notation here by lower case piece colour and the notation so I can easily load it by the file path
                notation = location.GetPieceColour().lower() + location.GetNotation().lower()
                img = pygame.image.load(notation+'.png').convert_alpha()
                img = pygame.transform.scale(img,(SQUARE_SIZE-self.__offset,SQUARE_SIZE-self.__offset))
                piece_images.append([img,location])
       if not StartState is None:
           for index in range(len(StartBoardState)):
               for item in range(len(StartBoardState[index])):
                   if not StartBoardState[index][item] is None:
                       self.__boardManager.RemoveFromList(StartBoardState[index][item])
                       StartBoardState[index][item] = None
           self.__initialiseBoard.CreateBoard(StartState)
       button_images = self.CreateImage('ResignButton.png',SQUARE_SIZE+100,SQUARE_SIZE+30,True,button_images)
       button_images = self.CreateImage('DrawOffer.png',SQUARE_SIZE+100,SQUARE_SIZE+30,True,button_images)
       button_images = self.CreateImage('AcceptDraw.png',SQUARE_SIZE+50,SQUARE_SIZE+10,True,button_images)
       button_images = self.CreateImage('RejectDraw.png',SQUARE_SIZE+50,SQUARE_SIZE+10,True,button_images)
       square_highlight_image = self.CreateImage('SquareHighlight.png',SQUARE_SIZE-30,SQUARE_SIZE-30,False)
       return piece_images,button_images,square_highlight_image

    #If the player moves a pawn to final rank, draw the promote window and get which the user clicks on
    def GetPromoteButtonClick(self,current_colour):
          queen_index,rook_index,knight_index,bishop_index = -1,-1,-1,-1
          for index in range(len(self.__piece_images)):
            row = self.__piece_images[index]
            #gets all the correct images from the list for the types of piece you can promote to
            if isinstance(row[1],Queen) and row[1].GetPieceColour() == current_colour:
              queen_index = index
            elif isinstance(row[1],Rook) and row[1].GetPieceColour() == current_colour:
              rook_index = index
            elif isinstance(row[1],Bishop) and row[1].GetPieceColour() == current_colour:
              bishop_index = index
            elif isinstance(row[1],Knight) and row[1].GetPieceColour() == current_colour:
              knight_index = index
          queen_img = self.__piece_images[queen_index][0]
          rook_img = self.__piece_images[rook_index][0]
          knight_img = self.__piece_images[knight_index][0]
          bishop_img = self.__piece_images[bishop_index][0]
          pygame.draw.rect(self.__screen,LIGHT_BLUE,pygame.Rect(100,200,312,200))
          #settings the coordinates of all the pieces
          queen_x = 100
          rook_x = 180
          bishop_x = 260
          knight_x = 340
          all_pieces_y = 300
          #draws all the piece type buttons to the screen
          self.DrawImage(queen_img,queen_x,all_pieces_y)
          self.DrawImage(rook_img,rook_x,all_pieces_y)
          self.DrawImage(bishop_img,bishop_x,all_pieces_y)
          self.DrawImage(knight_img,knight_x,all_pieces_y)
          #draws the text
          self.DrawText('What piece would you',self.__promote_font,100,210)
          self.DrawText('like to promote to?',self.__promote_font,100,240)
          #sets the collision windows - where you must click for it to register the click on that button
          queenRect = queen_img.get_rect()
          rookRect = rook_img.get_rect()
          knightRect = knight_img.get_rect()
          bishopRect = bishop_img.get_rect()
          queenRect.x = queen_x
          queenRect.y = all_pieces_y
          rookRect.x = rook_x
          rookRect.y = all_pieces_y
          bishopRect.x = bishop_x
          bishopRect.y = all_pieces_y
          knightRect.x = knight_x
          knightRect.y = all_pieces_y
          
          pygame.display.update()
          #gets the user's click on the appropriate button
          while True:
            for event in pygame.event.get():
             if event.type == pygame.MOUSEBUTTONDOWN:
               x,y = pygame.mouse.get_pos()
               if queenRect.collidepoint(x,y):
                 return Queen
               if rookRect.collidepoint(x,y):
                 return Rook
               if knightRect.collidepoint(x,y):
                 return Knight
               if bishopRect.collidepoint(x,y):
                 return Bishop
            self.__clock.tick(FPS)
    
    #gets the click of the player and returns the initial location and final location without yet validating it
    def GetPlayerMove(self,current_colour,gameState,moveManager):
       running = True
       selected_squares = []
       #gets all of the buttons and sets their collision windows
       Board = self.__boardManager.GetBoard()
       resign_button = self.__button_images[0]
       draw_button = self.__button_images[1]
       accept_draw_button = self.__button_images[2]
       reject_draw_button = self.__button_images[3]
       resignRect = resign_button.get_rect()
       drawRect = draw_button.get_rect()
       acceptdrawRect = accept_draw_button.get_rect()
       rejectdrawRect = reject_draw_button.get_rect()
       resignRect.x = 0
       resignRect.y = 540
       drawRect.x = 200
       drawRect.y = 540
       acceptdrawRect.x = 100
       acceptdrawRect.y = 300
       rejectdrawRect.x = 250
       rejectdrawRect.y = 300
       drawWindowActive = False

       while running == True:
         for event in pygame.event.get():
             #I treat clicking the quit button as equivalent to resigning
             if event.type == pygame.QUIT:
                 return -1,-1,-1,-1

             if event.type == pygame.MOUSEBUTTONDOWN:
               x,y = pygame.mouse.get_pos()
               #translating the mouse click into rows and cols that I can reference in the board
               col = x//SQUARE_SIZE
               row = y//SQUARE_SIZE
               
               #if clicks resign button then resign
               if resignRect.collidepoint(x,y):
                 self.DrawBoard(self.__isAI,current_colour)
                 return -1,-1,-1,-1
               
               #if draw is accepted, exit and draw
               elif acceptdrawRect.collidepoint(x,y) and drawWindowActive == True:
                 self.DrawBoard(self.__isAI,current_colour)
                 return -2,-2,-2,-2
               
               # if draw offer is rejected, must delete the draw window and draw the board to the original colour who clicked it
               elif rejectdrawRect.collidepoint(x,y) and drawWindowActive == True:
                 self.DestroyDrawWindow(current_colour)
                 self.DrawBoard(False,current_colour)
                 pygame.display.update()
                 drawWindowActive = False
               
               
               #if draw button is clicked then check whether a draw is forced or if we have to check if the opposition agrees
               elif drawRect.collidepoint(x,y):
                   moveCounter = moveManager.GetMoveCounter()
                   draw_by_threefold = gameState.GetThreefoldRepetition()
                   #forces a draw if there is a threefold repetition - 3 occurrences of same position with all same legal moves in each is a forced draw if requested
                   if draw_by_threefold == True:
                       return -2,-2,-2,-2
                   self.DrawBoard(self.__isAI,current_colour)
                   selected_squares = []
                   #forces draw by 50 move rule if applicable
                   if moveCounter >=100:
                       return -2,-2,-2,-2 
                   # draws the board in the opposite orientation since the other player is accepting or rejecting the draw, creates draw window
                   if self.__isAI == False:
                       if current_colour == 'B':
                          self.DrawBoard(False,'W')
                       else:
                          self.DrawBoard(False,'B')
                       self.CreateDrawWindow()
                       pygame.display.update()
                       drawWindowActive = True
                   else: 
                       #makes AI accept draws if losing and reject if winning or equal
                       prev_move_score = moveManager.GetPreviousBestMoveScore()
                       if current_colour == 'W':
                         if prev_move_score > 0 and prev_move_score != -100000:
                           return -2,-2,-2,-2
                         else:
                           print('AI will not draw')
                       else:
                         if prev_move_score < 0 and prev_move_score != -100000:
                           return -2,-2,-2,-2
                         else:
                           print('AI will not draw')
                           
               # if user hasn't yet clicked on any squares, but now just did then draw on the square highlights for valid moves and add it to user selected squares if valid  
               elif len(selected_squares) == 0 and 0<=row<=7 and 0<=col<=7 and drawWindowActive == False:
                    #inverts the row and col if applicable for black
                    row,col = self.CheckForInvertRanksAndFiles(row,col,current_colour)
                    if Board[row][col] != None and Board[row][col].GetPieceColour() == current_colour:
                       selected_squares.append([row,col])
                       #moves doesn't account for checks must all be legal
                       moves = Board[row][col].GetValidMoves(current_colour)
                       for move in moves:
                         if gameState.ValidInCheckMove(current_colour,col,row,move[1],move[0],Queen):
                            finalrank = move[0]
                            finalfile = move[1]
                            #inverts where we must draw square highlights if appropriate
                            square_highlight_y,square_highlight_x = self.CheckForInvertRanksAndFiles(finalrank,finalfile,current_colour)
                            #need to specifically draw the circle then draw the piece that was there if applicable on top of it so it doesn't cover the piece
                            if Board[finalrank][finalfile] != None:
                               target_piece = Board[finalrank][finalfile]
                               self.DrawImage(self.__square_highlight_image,(square_highlight_x*SQUARE_SIZE)+14,(square_highlight_y*SQUARE_SIZE)+14)
                               piece_found = False
                               index = 0
                               while piece_found == False and index<=len(self.__piece_images) -1:
                                   item = self.__piece_images[index]
                                   if str(target_piece) == str(item[1]):
                                       piece_image = item[0]
                                       piece_found = True
                                   index+=1
                                   
                               self.DrawImage(piece_image,(square_highlight_x*SQUARE_SIZE),(square_highlight_y*SQUARE_SIZE))
                            else:
                               #otherwise the square is empty so can just draw the circle
                               self.DrawImage(self.__square_highlight_image,(square_highlight_x*SQUARE_SIZE)+14,(square_highlight_y*SQUARE_SIZE)+14)
                       pygame.display.update()
                           
               elif drawWindowActive == False:
                    #if there has been a valid click already check this click
                    if 0<=row<=RANKS-1 and 0<=col<=FILES-1:
                        #invert rows and cols if necessary
                        row,col = self.CheckForInvertRanksAndFiles(row,col,current_colour)
                        #remove square highlights
                        self.DrawBoard(self.__isAI,current_colour)
                        #move specified retrieved
                        selected_squares.append([row,col])
                        initialrank = selected_squares[0][0]
                        initialfile = selected_squares[0][1]
                        finalrank = selected_squares[1][0]
                        finalfile = selected_squares[1][1]
                        chessMoveNotation = ChessMoveNotation([],False)
                        initial_rank_notation,initial_file_notation,final_rank_notation,final_file_notation = chessMoveNotation.ConvertRanksAndFiles(initialrank,initialfile,finalrank,finalfile)
                        target = Board[finalrank][finalfile]
                        #if trying to move to a square occupied by a piece that side owns invalid move empty squares selected
                        if target != None and target.GetPieceColour() == current_colour:
                            print("Can't capture own piece")
                            selected_squares = []
                        #if clicking same square empty it
                        elif (initialrank == finalrank and initialfile == finalfile):
                          print("Can't move to own square")
                          selected_squares = []
                        else:
                          #otherwise return the move choice so it can then be properly validated
                          return initialrank,initialfile,finalrank,finalfile
         self.__clock.tick(FPS)
