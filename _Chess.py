
from startScreens import StartScreens
from initialiseBoard import InitialiseBoard
import pygame
pygame.init()
from positionEvaluator import PositionEvaluator
from player import Player
from ai import AI
from playGame import PlayGame
from chessMoveNotation import ChessMoveNotation
from endScreen import EndScreen


def main():
   start = StartScreens()
   #get all the choices from the start screen selections
   #initialise the start screens
   hasQuit,choices,screen = start.StartGame() 
   if hasQuit == True:
     exit()
   #retrieve choices of playing AI or not, player one colour choice
   isAI = choices[0]
   #ai_depth is set to None if not playing an AI
   ai_depth = choices[1]
   colour_choice = choices[2]
   player_one_colour = colour_choice
   #sets the player two colour
   if player_one_colour == 'W':
     opponent_colour = 'B'
   else:
     opponent_colour = 'W'
   #create all the necessary objects
   board = InitialiseBoard(screen,player_one_colour,opponent_colour,isAI)
   #create the initial board state
   StartState = None
   board.CreateBoard(StartState)
   #get all the necessary objects
   boardManager = board.GetBoardManager()
   userInterface = board.GetUserInterface()
   moveManager = board.GetMoveManager()
   gameState = board.GetGameState()
   getPossibleMoves = board.GetPossibleMoves()
   inspectSquare = board.GetInspectSquare()
   #let the initial position be included as a possible draw by threefold repetition need to have initial board state saved
   #threefold repetition if all same moves are possible in the same position - this occurs three times
   #gets all the images now that the board has been created
   userInterface.RunGetImages(StartState)
   #draw the board to the screen in the appropriate orientation
   if isAI == True and player_one_colour == 'B':
      userInterface.DrawBoard(isAI,'B')
   else:
      userInterface.DrawBoard(isAI,'W')
   pygame.display.update() 
   positionEvaluator = PositionEvaluator(boardManager,gameState)
   turns = -1
   player_one = Player(moveManager,boardManager,player_one_colour,gameState,userInterface,True,getPossibleMoves,inspectSquare)
   #create the appropriate opponent object depending on whether user wants to play an AI or another player
   if isAI == True:
       opponent = AI(moveManager,boardManager,gameState,positionEvaluator,userInterface,opponent_colour,getPossibleMoves,inspectSquare)
   else:
       opponent = Player(moveManager,boardManager,opponent_colour,gameState,userInterface,False,getPossibleMoves,inspectSquare)
       
   game = PlayGame(player_one,opponent,player_one_colour,opponent_colour,ai_depth)
   isCheckmate = False
   isDraw= False
   hasResigned = False
   #begin the game loop
   while not isCheckmate and not isDraw and not hasResigned:
      isCheckmate,current_colour,isDraw,hasResigned = game.GameLoop(turns,moveManager)
      turns+=1
   #current_colour has lost
   if current_colour == 'W':
     winner_colour = 'B'
   else:
     winner_colour = 'W'
   #create all the chess move notation from the full move list
   move_list = moveManager.GetMoveList()
   move_notation = ChessMoveNotation(move_list,isCheckmate)
   move_notation.CreateChessMoveNotation()
   chess_move_list = move_notation.GetChessMoveNotation()
   #display the end screen asking the user if they want final board state along with chess move notation list saved to a file
   endScreen = EndScreen(isCheckmate,isDraw,screen,chess_move_list,boardManager)
   endScreen.EndGame(winner_colour,current_colour)
   

#ensures code here runs when it's not imported but is specifically ran
if __name__ == '__main__':
    main()