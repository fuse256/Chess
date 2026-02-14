from pawn import Pawn

class Player:
    def __init__(self,moveManager,boardManager,player_colour,gameState,userInterface,isPlayerOne,getPossibleMoves,inspectSquare):
        self.__moveManager = moveManager
        self.__boardManager = boardManager
        self.__Board = self.__boardManager.GetBoard()
        self.__player_colour = player_colour
        self.__gameState = gameState
        self.__userInterface = userInterface
        self.__isPlayerOne = isPlayerOne
        self.__getPossibleMoves = getPossibleMoves
        self.__inspectSquare = inspectSquare
    #this method retrieves the move played by a player, ensures it is valid move and plays the move
    def GetMove(self,current_colour,ai_depth):
        #outputs the appropriate message for the turn
        if self.__isPlayerOne == True:
            print('Player one move')
        else:
            print('Player two move')
        #sees if player was checkmated or drew on previous turn if so leaves, otherwise gets move
        castling_moves,en_passant_moves = self.__moveManager.GetCastlingAndEnPassantMoves(current_colour)
        self.__boardManager.AddToBoardStates(en_passant_moves,castling_moves,current_colour)
        initialrank,initialfile,finalrank,finalfile,isCheckmate,isDraw,hasQuit = self.__moveManager.GetValidMove(current_colour,self.__gameState)
        if isCheckmate == True or isDraw == True or hasQuit == True:
            #don't play any move since game ended on previous turn
            return isCheckmate,current_colour,isDraw,hasQuit
        
        piece = self.__Board[initialrank][initialfile]
        #see if any other pieces of same type can move to specified location
        other_piece_moves = self.__moveManager.GetOtherPieceMoves(piece,finalrank,finalfile,current_colour,self.__gameState)
        #50 move rule counter resets if not a pawn move and not a capture, done here          
        if isinstance(self.__Board[initialrank][initialfile],Pawn) or self.__Board[finalrank][finalfile] != None:
          self.__moveManager.ResetMoveCounter()
        else:
          self.__moveManager.IncreaseMoveCounter()
        #getting captured piece so it can be removed from list
        if self.__Board[finalrank][finalfile] != None:
          captured_piece = self.__Board[finalrank][finalfile]
          isCapture = True
        else:
          captured_piece = None
          isCapture = False
        #handles castling, en passant and pawn promotion logic separately if applicable
        initialrookrank,initialrookfile,finalrookrank,finalrookfile = self.__moveManager.MoveRookCastle(initialrank,initialfile,finalfile,current_colour,self.__gameState)
        hasPromoted,pawn,promoted = self.__moveManager.PawnPromotion(initialrank,initialfile,finalrank,finalfile,None,current_colour,False,self.__gameState,captured_piece)
        en_passant_captured_pawn = self.__moveManager.EnPassantMove(initialrank,initialfile,finalrank,finalfile,captured_piece)
        self.__boardManager.RemoveFromList(captured_piece)
        if hasPromoted != True and en_passant_captured_pawn is None: #not en passant or pawn promotion
            self.__boardManager.UpdateBoard([initialrank,initialfile],[finalrank,finalfile])
        #need last move for en passant checks
        self.__moveManager.SetLastMove([initialrank,initialfile,finalrank,finalfile,piece,captured_piece])
        #need to see if it's a check so can add it to move list as necessary
        if current_colour == 'W':
           #doing it for other colour since the check would be on the opponent
           isCheck = self.__boardManager.CheckSquareAttacked('B',False,True,self.__getPossibleMoves,self.__gameState,self.__inspectSquare)
        else:
           isCheck = self.__boardManager.CheckSquareAttacked('W',False,True,self.__getPossibleMoves,self.__gameState,self.__inspectSquare)
        
        #en passant is only capture where the piece being captured is not the square the piece moves to so handled separately
        if not en_passant_captured_pawn is None:
            isCapture = True

        self.__moveManager.AddToMoveList([initialrank,initialfile,finalrank,finalfile,isCheck,isCapture,piece.GetNotation(),other_piece_moves])
        #update locations     
        piece.SetLocation(finalrank,finalfile)
        #show the move on the UI
        self.__userInterface.PlayMove(current_colour)
        #add the new board to board states
        return isCheckmate,current_colour,isDraw,hasQuit
