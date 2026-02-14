from rook import Rook
from king import King
from pawn import Pawn
from queen import Queen
from chessMoveNotation import ChessMoveNotation
from knight import Knight
from bishop import Bishop
from Stack import Stack

class MoveManagement:
    def __init__(self,userInterface,boardManager,inspectSquare,getPossibleMoves):
        self.__MoveCounter = 0
        self.__move_list = Stack([])
        self.__userInterface = userInterface
        self.__boardManager = boardManager
        self.__Board = self.__boardManager.GetBoard()
        self.__inspectSquare = inspectSquare
        self.__getPossibleMoves = getPossibleMoves
        self.__previous_ai_move_score = -100000
        #following's purpose is so I don't need to run isCheck to add and remove from move list as I go
        self.__lastMove = []
     
    #retrieve the most recent evaluated score from minimax in order to see if ai will choose to draw
    def GetPreviousBestMoveScore(self):
        return self.__previous_ai_move_score
    
    #last played move
    def GetLastMove(self):
        return self.__lastMove

    #set last move
    def SetLastMove(self,move):
        self.__lastMove = move
     
    #update most recent evaluated minimax score
    def SetPreviousBestMoveScore(self,score):
        self.__previous_ai_move_score = score
     
    #increment move counter
    def IncreaseMoveCounter(self):
        self.__MoveCounter +=1
 
    #retrieve the list
    def GetMoveList(self):
        return self.__move_list.GetStackCopy()

    #append to move list
    def AddToMoveList(self,item):
        self.__move_list.Push(item)

    #remove last item from move list
    def RemoveFromMoveList(self):
        if not self.__move_list.IsEmpty():
           self.__move_list.Pop()
    
    #reset move counter for 50 move rule if pawn move/capture occurs
    def ResetMoveCounter(self):
        self.__MoveCounter = 0
      
    #set move counter equal to a value
    def SetMoveCounter(self,value):
        self.__MoveCounter = value
     
    #retrieve the move counter
    def GetMoveCounter(self):
        return self.__MoveCounter

   # see if a pawn promoting move has been played, if a player then display promote window, get user choice and make the move, if AI then promote to queen
    def PawnPromotion(self,initialrank,initialfile,finalrank,finalfile,toPromote,current_colour,isAI,gameState,captured_piece,isValidInCheckMove=False):
        piece = self.__Board[initialrank][initialfile]
        if isinstance(piece,Pawn) and ((finalrank == 0 and piece.GetPieceColour() == 'W') or (finalrank == 7 and piece.GetPieceColour() == 'B')):
           #pawn promotion move
           if isAI == False:
              #get user piece choice
              pieceType = self.__userInterface.GetPromoteButtonClick(current_colour)
           else:
              #choose each promoting piece for AI
              pieceType = toPromote
           #ValidInCheckMove needs to check if the move is possible
           #if possible for queen then possible for every piece
           #delete previous pawn
           self.__boardManager.DeletePiece(initialrank,initialfile)
           self.__boardManager.RemoveFromList(piece)
           #create new piece
           promoted = pieceType(current_colour,self.__boardManager,self.__inspectSquare,self,self.__getPossibleMoves,gameState,finalrank,finalfile)
           self.__boardManager.MakePiece(finalrank,finalfile,promoted)
           if isValidInCheckMove == False:
              #set last move as this move if it wasn't ran from valid in check move method
              self.SetLastMove([initialrank,initialfile,finalrank,finalfile,piece,captured_piece])
           return True,piece,promoted
        return False,None,None
    
    #see if an en passant move has occurred, if so update the board as necessary
    def EnPassantMove(self,initialrank,initialfile,finalrank,finalfile,captured_piece,isValidInCheckMove=False):
         piece = self.__Board[initialrank][initialfile]
         if isinstance(piece,Pawn) and finalfile !=initialfile and self.__Board[finalrank][finalfile] == None:
            #is an en passant move if a pawn is moving to a different file onto an empty square
            #now delete where the enemy pawn would be
            if piece.GetPieceColour() == 'W':
               en_passant_captured_pawn = self.__Board[finalrank+1][finalfile]
               self.__boardManager.DeletePiece(finalrank+1,finalfile)
            else:
               en_passant_captured_pawn = self.__Board[finalrank-1][finalfile]
               self.__boardManager.DeletePiece(finalrank-1,finalfile)
            self.__boardManager.UpdateBoard([initialrank,initialfile],[finalrank,finalfile])
            if isValidInCheckMove == False:
               self.SetLastMove([initialrank,initialfile,finalrank,finalfile,piece,captured_piece])
            piece.SetLocation(finalrank,finalfile)
            self.__boardManager.RemoveFromList(en_passant_captured_pawn)
            return en_passant_captured_pawn
         return None
    
    #for castling for a certain colour and a certain direction return where the rook would be moving from and to
    def GetCastleRookMovement(self,current_colour,initialfile,finalfile):
        if current_colour == 'W':
           if finalfile == initialfile +2:
              return 7,7,7,5
           if finalfile == initialfile -2:
              return 7,0,7,3
        else:
           if finalfile == initialfile +2:
              return 0,7,0,5
           if finalfile == initialfile -2:
              return 0,0,0,3
        return -1,-1,-1,-1

    #this method moves the rooks for a castling move that is occurring - handled separately since castling is the only move where multiple pieces move
    def MoveRookCastle(self,initialrank,initialfile,finalfile,current_colour,gameState):
        piece = self.__Board[initialrank][initialfile]
        if isinstance(piece,King):
            initialrookrank,initialrookfile,finalrookrank,finalrookfile = self.GetCastleRookMovement(current_colour,initialfile,finalfile)
            if initialrookrank == -1:
                #not a castling move
                return 0,0,0,0
            rook = self.__Board[initialrookrank][initialrookfile]
            if not isinstance(rook,Rook) or rook.GetHasMoved() == True:
                #not a possible castling move
                return 0,0,0,0
            rook.SetLocation(finalrookrank,finalrookfile)
            rook.SetHasMoved(True)
            self.__boardManager.UpdateBoard([initialrookrank,initialrookfile],[finalrookrank,finalrookfile])
            return initialrookrank,initialrookfile,finalrookrank,finalrookfile
        return 0,0,0,0

    #order the moves by the MVV - LVA move ordering algorithm, put all captures first in moves list
    def CapturesOrdering(self,captures):
        value_captures = []
        #loop through captures list
        while len(captures) >0:
            max_value = 0
            index_1 =0
            #finds the maximum piece value for the piece being captured
            while index_1 < len(captures):
               value = self.__Board[captures[index_1][2]][captures[index_1][3]].GetValue()
               if value > max_value:
                   max_value = value
               index_1+=1
            
            index_2 = 0
            #loop through again
            while index_2 < len(captures):
                 value = self.__Board[captures[index_2][2]][captures[index_2][3]].GetValue()
                 if value == max_value:
                     #for every captured piece equal in value to this maximum value we add it to a new list
                     value_captures.append([captures[index_2][0],captures[index_2][1],captures[index_2][2],captures[index_2][3],max_value])
                     #we then remove all these pieces equal to this value
                     captures.pop(index_2)
                 index_2+=1       
        #this process is then repeated in this loop to this return a list sorted by most valuable victim
        #now need to sort it by least valuable attacker
        index_1 = 0
        sorted_captures = []
        while index_1 < len(value_captures):
            vicvalue = value_captures[index_1][4]
            attvalues = []
            while index_1< len(value_captures) and value_captures[index_1][4] == vicvalue:
                #find the corresponding attacker value to this highest victim value
                #add to new list
                attvalue = self.__Board[value_captures[index_1][0]][value_captures[index_1][1]].GetValue()
                attvalues.append([value_captures[index_1][0],value_captures[index_1][1],value_captures[index_1][2],value_captures[index_1][3],attvalue])
                index_1+=1
            #at this stage will have a list of all attackers of this specific victim value
            while len(attvalues)>0:
                min_value = 1000
                min_index = 0
                index_2=0
                #now loop through attacker values
                #find lowest value attacker
                while index_2 < len(attvalues):
                    value = self.__Board[attvalues[index_2][0]][attvalues[index_2][1]].GetValue()
                    if value < min_value:
                        min_value = value
                        min_index = index_2
                    index_2+=1
                move = attvalues[min_index]
                piece = self.__Board[move[0]][move[1]]
                #if en passant move
                if move[0] == move[2] and isinstance(piece,Pawn):
                     #add correct capture for en passant
                     if piece.GetPieceColour() == 'W':
                         sorted_captures.append([move[0],move[1],move[0]-1,move[3]])
                     else:
                         sorted_captures.append([move[0],move[1],move[0]+1,move[3]])
                else:
                   #otherwise add the capture as normal
                   sorted_captures.append([move[0],move[1],move[2],move[3]])
                #then remove this lowest attacker value
                attvalues.pop(min_index)
        #this then continues looping through, finding all the attackers for each highest victim value, finding the smallest attacker value, adding on that move, then removing it and looping through again
        #process continues, and this sorts the captures by MVV - LVA move ordering.
        return sorted_captures

    #this code returns a list of all valid moves, if ran for AI will do captures ordering and will not account for checks, otherwise will just get list of valid legal moves
    #I specifically don't account for checks in this method for the AI since if I prune that branch anyway by alpha beta pruning then having ran ValidInCheckMove for it
    #would be very time inefficient

    def GetAllValidMoves(self,current_colour,moveOrdering,gameState,isInitialAIMove=False):
        allmoves = []
        moves = []
        captures = []
        piece_classes = ['K','Q','R','B','N','P']
        for notation in piece_classes:
          piece_list = self.__boardManager.GetList(notation)
          #gets all the piece lists, now loop through each piece
          for instance in piece_list:
            if instance.GetPieceColour() == current_colour:
               #piece belonging to current player
               Rank,File = instance.GetLocation()
               piece_moves = instance.GetValidMoves(current_colour)
               for move in piece_moves:
                  #move = [finalrank,finalfile]
                  if isinstance(instance,Pawn) and ((current_colour == 'W' and move[0] == 0) or (current_colour == 'B' and move[0] == 7)) and not isinstance(self.__Board[move[0]][move[1]],King):
                     moves.append([Rank,File,move[0],move[1],Queen])
                     moves.append([Rank,File,move[0],move[1],Rook])
                     moves.append([Rank,File,move[0],move[1],Bishop])
                     moves.append([Rank,File,move[0],move[1],Knight])
                  elif self.__Board[move[0]][move[1]] != None and not isinstance(self.__Board[move[0]][move[1]],King):
                     #must be a capture in this case
                     captures.append([Rank,File,move[0],move[1]])
                  elif self.__Board[move[0]][move[1]] == None and isinstance(instance,Pawn) and File != move[1]:
                      #it is an en passant move
                      #must adjust final rank, final file for en passant to be the pawn that is captured which is not the square that the attacking pawn moves to
                      if instance.GetPieceColour() == 'W':
                          captures.append([Rank,File,move[0]+1,move[1]])
                      else:
                          captures.append([Rank,File,move[0]-1,move[1]])
                  #checking if it's a pawn promotion move
                  elif not isinstance(self.__Board[move[0]][move[1]],King):
                      #add the move as normal
                      moves.append([Rank,File,move[0],move[1]])
         #now 2d array of initialrank,initialfile,finalrank,finalfile
   
         #note that moving into check or illegal moves when in check are added here, this logic is handled in minimax
         #that way only evaluate non pruned branches to be legal
         #so note now I have a full list of all moves regardless of if in check or not 
         #now implementing MVV-LVA move ordering to improve efficiency of alpha beta pruning by trying to check best moves first
         #captures list is of format [attackerrank,attackerfile,victimrank,victimfile]
         #sorted by victim value DESC then attacker value ASC 
        if moveOrdering == True:
            #for minimax we do captures ordering
            sorted_captures = self.CapturesOrdering(captures)
                 
            for move in sorted_captures:
               allmoves.append(move)
            for move in moves:
               allmoves.append(move)
        else:
            #otherwise I must account for checks here
            sorted_captures = captures
            for move in sorted_captures:
               if len(move) == 5:
                  if gameState.ValidInCheckMove(current_colour,move[1],move[0],move[3],move[2],move[4]):
                     allmoves.append(move)
               else:
                  if gameState.ValidInCheckMove(current_colour,move[1],move[0],move[3],move[2]):
                     allmoves.append(move)

            for move in moves:
               if len(move) == 5:
                   if gameState.ValidInCheckMove(current_colour,move[1],move[0],move[3],move[2],move[4]):
                      allmoves.append(move)
               else:
                   if gameState.ValidInCheckMove(current_colour,move[1],move[0],move[3],move[2]):
                      allmoves.append(move)

            #thus this is a list of all valid, legal moves

        return allmoves 

    #this method gets the user's input and ensures it is legal
    def GetValidMove(self,current_colour,gameState):
        #if checkmate or draw then leave no need to retrieve a move
        if gameState.isCheckmate(current_colour):
            return 0,0,0,0,True,False,False
        
        if gameState.isDraw(current_colour):
            return 0,0,0,0,False,True,False
 
        Valid = False

        while Valid == False:
            #retrieve player clicks
            initialrank,initialfile,finalrank,finalfile = self.__userInterface.GetPlayerMove(current_colour,gameState,self)
            #if resign or quit then leave
            if initialrank == -1:
                return 0,0,0,0,False,False,True
            #if accepted a draw offer then leave
            if initialrank == -2:
                return 0,0,0,0,False,True,False
            piece = self.__Board[initialrank][initialfile]
            if piece != None:
                   moves = piece.GetValidMoves(current_colour)
                   if  [finalrank,finalfile] not in moves or piece.GetPieceColour() != current_colour or not gameState.ValidInCheckMove(current_colour,initialfile,initialrank,finalfile,finalrank,Queen):
                        #if tried to play a move not in moves list, move enemy piece or expose a check/stay in check it's invalid
                        print('Invalid move')
                   else:
                      if isinstance(piece,King):
                         #can now check for castling move
                         if finalfile-initialfile == 2:
                             #if target rook can be legally castled with then valid
                             if piece.GetPieceColour() == 'W' and isinstance(self.__Board[7][7],Rook) and self.__Board[7][7].GetHasMoved() == False:
                                 Valid = True
                             elif piece.GetPieceColour() == 'B' and isinstance(self.__Board[0][7],Rook) and self.__Board[0][7].GetHasMoved() == False:
                                 Valid = True
                             else:
                                 print("Invalid castling attempt")
                         elif initialfile - finalfile == 2:
                             if piece.GetPieceColour() == 'W' and isinstance(self.__Board[7][0],Rook) and self.__Board[7][0].GetHasMoved() == False:
                                 Valid = True
                             elif piece.GetPieceColour() == 'B' and isinstance(self.__Board[0][0],Rook) and self.__Board[0][0].GetHasMoved() == False:
                                 Valid = True
                             else:
                                 print("Invalid castling attempt")
                         else:
                             Valid = True
                      else:
                         Valid = True
        #update the has moved status to ensure no illegal castling can occur
        if (isinstance(piece,King) or isinstance(piece,Rook)):
           piece.SetHasMoved(True)

        return initialrank,initialfile,finalrank,finalfile,False,False,False

    #gets a list of all other pieces of the same type that can move to the same square
    def GetOtherPieceMoves(self,piece,finalrank,finalfile,current_colour,gameState):
       other_piece_moves = []
       if piece.GetNotation() != 'P':
           #will all be pieces of same type by getting this list
           piece_type_list = self.__boardManager.GetList(piece.GetNotation())
           for item in piece_type_list:
             if item != piece and item.GetPieceColour() == current_colour:
                moves = item.GetValidMoves(current_colour)
                #other moves list retrieved
                index = 0
                found = False
                other_initialrank,other_initialfile = item.GetLocation()
                while index <=len(moves) -1 and found == False:
                   move = moves[index]
                   other_finalrank = move[0]
                   other_finalfile = move[1]
                   if other_finalrank == finalrank and other_finalfile == finalfile:
                      #it can move to the same square as the other piece
                      if gameState.ValidInCheckMove(current_colour,other_initialfile,other_initialrank,other_finalfile,other_finalrank):
                         #and is valid and legal
                         other_piece_moves.append([other_initialrank,other_initialfile])
                         found = True
                   index+=1
       return other_piece_moves

    def GetCastlingAndEnPassantMoves(self,current_colour):
        king_list = self.__boardManager.GetList('K')
        pawn_list = self.__boardManager.GetList('P')
        castling_moves = []
        en_passant_moves = []
        for king in king_list:
            castling_moves = king.Castling(castling_moves,'Kingside',current_colour)
            castling_moves = king.Castling(castling_moves,'Queenside',current_colour)
        for pawn in pawn_list:
            current_en_passant_move = pawn.GetValidMoves(current_colour,True)
            en_passant_moves.append(current_en_passant_move)
        return castling_moves,en_passant_moves


    def DisplayNotationList(self,isCheckmate):
       chessMoveNotation = ChessMoveNotation(self.__move_list.GetStackCopy(),isCheckmate)
       chessMoveNotation.CreateChessMoveNotation()
       notation_list = chessMoveNotation.GetChessMoveNotation()
       print('Current moves played are:')
       print(notation_list)
       print('Total number of moves played by each player is:',len(notation_list))
    
    #this method undo's moves as necessary from minimax/valid in check move
    def UndoMoves(self,initialrank,initialfile,finalrank,finalfile,hasPromoted,en_passant_captured_pawn,captured_piece,pawn,isMinimax,previous_last_move):
        if captured_piece != None:
           #recreate any captured piece if necessary
           self.__boardManager.AddToList(captured_piece)
        if hasPromoted == True:
            piece = self.__Board[finalrank][finalfile]
            #delete promoted piece
            self.__boardManager.RemoveFromList(piece)
            self.__boardManager.DeletePiece(finalrank,finalfile)
            #recreate initial pawn
            self.__boardManager.MakePiece(initialrank,initialfile,pawn)
            self.__boardManager.AddToList(pawn)
            #recreate any piece the pawn may have captured in a promoting move
            self.__boardManager.MakePiece(finalrank,finalfile,captured_piece)

        elif not en_passant_captured_pawn is None:
            #if en passant occurred
            self.__boardManager.UpdateBoard([finalrank,finalfile],[initialrank,initialfile])
            #recreate the attacking and victim pawn in their correct locations
            if en_passant_captured_pawn.GetPieceColour() == 'B':
                self.__boardManager.MakePiece(finalrank+1,finalfile,en_passant_captured_pawn)
            else:
                self.__boardManager.MakePiece(finalrank-1,finalfile,en_passant_captured_pawn)
            self.__boardManager.AddToList(en_passant_captured_pawn)
        else:
            #otherwise just move the piece back and re make a captured piece as necessary
            self.__boardManager.UpdateBoard([finalrank,finalfile],[initialrank,initialfile])
            self.__boardManager.MakePiece(finalrank,finalfile,captured_piece)
        if isMinimax == False:
           #never add to move list in minimax since I only need to check the last move in minimax which is a separate variable thus no need to remove
           self.RemoveFromMoveList()
        if not previous_last_move is None:
           #is none in valid in check move where this step would not be necessary
           self.SetLastMove(previous_last_move)
