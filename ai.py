import math
from chessMoveNotation import ChessMoveNotation
from pawn import Pawn
from king import King
from rook import Rook
from queen import Queen
import time

class AI:
    def __init__(self,moveManager,boardManager,gameState,positionEvaluator,userInterface,ai_colour,getPossibleMoves,inspectSquare):
        self.__gameState = gameState
        self.__positionEvaluator = positionEvaluator
        self.__moveManager = moveManager
        self.__boardManager = boardManager
        self.__Board =  self.__boardManager.GetBoard()
        self.__userInterface = userInterface
        self.__ai_colour = ai_colour  
        self.__getPossibleMoves = getPossibleMoves
        self.__inspectSquare = inspectSquare
        self.__nodeCount = 0

    #the following method handles one specific move in minimax
    #it performs the move, runs minimax algorithm on it then undo's the move and sets all relevant variables back to their original values
    def MoveInMinimax(self,move,current_colour,isMaximiser,depth,alpha,beta,runningAlphaBeta):
        #gets the captured piece so it can be recreated on undoing moves
        self.__nodeCount += 1
        if self.__Board[move[2]][move[3]] != None:
           captured_piece = self.__Board[move[2]][move[3]]
        else:
           captured_piece = None
        chessMoveNotation = ChessMoveNotation([],False)
        initial_rank_notation,initial_file_notation,final_rank_notation,final_file_notation = chessMoveNotation.ConvertRanksAndFiles(move[0],move[1],move[2],move[3])
        move_notation = str(initial_file_notation) + str(initial_rank_notation) + str(final_file_notation) + str(final_rank_notation)
        path = [move_notation]
        castling_moves,en_passant_moves = self.__moveManager.GetCastlingAndEnPassantMoves(current_colour)
        self.__boardManager.AddToBoardStates(en_passant_moves,castling_moves,current_colour)
        current_move_counter = self.__moveManager.GetMoveCounter() 
        #need to know last move since for en passant the pawn move 2 squares forward must have been the last move
        current_last_move = self.__moveManager.GetLastMove()
        self.__boardManager.RemoveFromList(captured_piece)
        if isinstance(self.__Board[move[0]][move[1]],Pawn) or self.__Board[move[2]][move[3]] != None:
            #reset move counter for 50 move rule draw if pawn move/capture
            self.__moveManager.ResetMoveCounter()
        else:
            #increase move counter otherwise
            self.__moveManager.IncreaseMoveCounter()
        if isinstance(self.__Board[move[0]][move[1]],King) and abs(move[3]-move[1]) == 2:
            #if castling move then move the rooks
            initialrookrank,initialrookfile,finalrookrank,finalrookfile = self.__moveManager.MoveRookCastle(move[0],move[1],move[3],current_colour,self.__gameState)    
        piece = self.__Board[move[0]][move[1]]
        #check for pawn promotion and en passant, if applicable then update board as appropriate
        if len(move) == 5:
           hasPromoted,pawn,promoted = self.__moveManager.PawnPromotion(move[0],move[1],move[2],move[3],move[4],current_colour,True,self.__gameState,captured_piece)
        else:
           hasPromoted = False
           pawn = None
           promoted = None
        en_passant_captured_piece = self.__moveManager.EnPassantMove(move[0],move[1],move[2],move[3],captured_piece)
        if hasPromoted == False and en_passant_captured_piece is None:
            #update the board and play the move as normal otherwise
            self.__boardManager.UpdateBoard([move[0],move[1]],[move[2],move[3]])
            piece.SetLocation(move[2],move[3])
            #setting last move here just for en passant which needs to know last move - but don't need move list in full
            self.__moveManager.SetLastMove([move[0],move[1],move[2],move[3],piece,captured_piece])
        if isinstance(piece,King) or isinstance(piece,Rook):
            #get has moved status before playing the move so it can be set back to original value
            original_has_moved = piece.GetHasMoved()
            piece.SetHasMoved(True)
        if current_colour == 'W':
            #run minimax for opposite player, at 1 less depth.
            score,path = self.Minimax(not isMaximiser,depth-1,'B',alpha,beta,runningAlphaBeta)#0 is
        else:
            score,path = self.Minimax(not isMaximiser,depth-1,'W',alpha,beta,runningAlphaBeta)#0 is
        #reset move counter
        self.__moveManager.SetMoveCounter(current_move_counter)
        if isinstance(self.__Board[move[2]][move[3]],King) and abs(move[3]-move[1]) == 2:
           rook = self.__Board[finalrookrank][finalrookfile]
           #if castling move played then the rook will not have moved previously thus set to initial and False for has moved
           if isinstance(rook,Rook):
              rook.SetLocation(initialrookrank,initialrookfile)
              rook.SetHasMoved(False)
           self.__boardManager.UpdateBoard([finalrookrank,finalrookfile],[initialrookrank,initialrookfile])
        #undoes the played moves
        self.__moveManager.UndoMoves(move[0],move[1],move[2],move[3],hasPromoted,en_passant_captured_piece,captured_piece,pawn,True,current_last_move)
        piece.SetLocation(move[0],move[1])
        if isinstance(piece,King) or isinstance(piece,Rook):
            #resets the has moved
            piece.SetHasMoved(original_has_moved)
        self.__boardManager.RemoveFromBoardStates()
        return score,path

    #this method recursively plays all of the AI's possible moves, then all of player's possible moves, and so on up until the game ends or until the specified depth is reached
    #depth being the number of runs - depth 1 is just AI, depth 2 is AI + player, depth 3 is AI + player + AI and so on
    #once leaf node reached get score of the position
    #maximiser chooses highest possible scores, minimiser chooses smallest possible scores
    #current best possible move score stored by alpha and beta
    #if current best move in a branch is worse than a previously found better move, can move on from that branch.


    def Minimax(self,isMaximiser,depth,current_colour,alpha,beta,runningAlphaBeta):
        isCheckmate = self.__gameState.isCheckmate(current_colour)
        isDraw = self.__gameState.isDraw(current_colour,True)
        if depth == 0 or isCheckmate == True or isDraw == True:
            #if it's a leaf node then get the score
            score = self.__positionEvaluator.EvaluatePosition(current_colour,self.__moveManager,self.__getPossibleMoves,self.__inspectSquare,isCheckmate,isDraw) 
            return score,[]
        #gets all valid pseudo legal moves - don't fully validate until necessary since the node may be pruned
        moves =  self.__moveManager.GetAllValidMoves(current_colour,True,self.__gameState)
        if isMaximiser == True:
           #values ensure any possible move is greater than -inf, less than inf
           minbestScore = -math.inf
        else:
           maxbestScore = math.inf
        index=0
        best_path = []
        while index < len(moves):
            #only need to specifically promote to queen here as if valid for queen valid for all promote piece types
            if not self.__gameState.ValidInCheckMove(current_colour,moves[index][1],moves[index][0],moves[index][3],moves[index][2],Queen):
                    index+=1
            else:
                move = moves[index]
                #run minimax algorithm on every possible move
                score,path = self.MoveInMinimax(move,current_colour,isMaximiser,depth,alpha,beta,runningAlphaBeta)
                #score is False if it's not a valid castling move
                index+=1
                chessMoveNotation = ChessMoveNotation([],False)
                if isMaximiser == True:
                    if score >minbestScore:
                        minbestScore = score
                        initial_rank_notation,initial_file_notation,final_rank_notation,final_file_notation = chessMoveNotation.ConvertRanksAndFiles(move[0],move[1],move[2],move[3])
                        move_notation = str(initial_file_notation) + str(initial_rank_notation) + str(final_file_notation) + str(final_rank_notation)
                        best_path = [move_notation] + path
                    if score >= alpha and runningAlphaBeta == True:
                        #I know that for the maximiser the move it will pick will always have a score of greater than or equal to alpha
                        alpha = score 
                else:
                    if score < maxbestScore:
                        maxbestScore = score
                        initial_rank_notation,initial_file_notation,final_rank_notation,final_file_notation = chessMoveNotation.ConvertRanksAndFiles(move[0],move[1],move[2],move[3])
                        move_notation = str(initial_file_notation) + str(initial_rank_notation) + str(final_file_notation) + str(final_rank_notation)
                        best_path = [move_notation] + path
                    if score <= beta and runningAlphaBeta == True:
                        #I know that for the minimiser the move it will pick will always have a score of less than or equal to beta
                        beta = score 
                if beta <= alpha and runningAlphaBeta == True:
                    #this is the core of the alpha beta pruning algorithm. Current best option is worse than a previously explored branch so it can be pruned.
                    break
        #return scores when finished looping through all moves
        if isMaximiser == True:
            return minbestScore,best_path
        else:
            return maxbestScore,best_path     
    
    #this method gets the move of the AI that is played after the minimax algorithm
    def GetMove(self,current_colour,depth):
        start_time = time.perf_counter()
        #if the game has ended then leave the method
        castling_moves,en_passant_moves = self.__moveManager.GetCastlingAndEnPassantMoves(current_colour)
        self.__boardManager.AddToBoardStates(en_passant_moves,castling_moves,current_colour)
        if self.__gameState.isCheckmate(current_colour) == True:
            return True,current_colour,False,False
        if self.__gameState.isDraw(current_colour) == True:
            return False,current_colour,True,False
        if current_colour == 'B':
            isMaximiser = False
        else:
            isMaximiser = True
        print('ai')
        score = self.__positionEvaluator.EvaluatePosition(current_colour,self.__moveManager,self.__getPossibleMoves,self.__inspectSquare,False,False) 
        #get full list of all moves
        moves = self.__moveManager.GetAllValidMoves(current_colour,True,self.__gameState,True)
        scores = []#2d array of scores and move
        index = 0
        runningAlphaBeta = True
        chessMoveNotation = ChessMoveNotation([],False)
        while index < len(moves):
            if not self.__gameState.ValidInCheckMove(current_colour,moves[index][1],moves[index][0],moves[index][3],moves[index][2],Queen):
                     index+=1
            else:
                move = moves[index]
                #run minimax algorithm on all possible moves
                score,resulting_path = self.MoveInMinimax(move,current_colour,isMaximiser,depth,-math.inf,math.inf,runningAlphaBeta)
                #get each move that corresponds to each score
                initial_rank_notation,initial_file_notation,final_rank_notation,final_file_notation = chessMoveNotation.ConvertRanksAndFiles(move[0],move[1],move[2],move[3])
                move_notation = str(initial_file_notation) + str(initial_rank_notation) + str(final_file_notation) + str(final_rank_notation)
                best_path = [move_notation] + resulting_path
                if len(move) == 5:
                   scores.append([moves[index][0],moves[index][1],moves[index][2],moves[index][3],moves[index][4],score,best_path])
                else:
                   scores.append([moves[index][0],moves[index][1],moves[index][2],moves[index][3],score,best_path])

                index+=1
        maxbestScore = math.inf
        minbestScore = -math.inf
        bestIndex = 0
        #find the move that corresponds to the maximum/minimum score depending on if is maximiser or not - white being maximiser
        #need to ensure AI chooses quickest checkmate
        checkmate_indexes = []
        for index in range(len(scores)):
            if len(scores[index]) == 7:
               currentScore = scores[index][5]
            else:
               currentScore = scores[index][4]
            if isMaximiser == True:
                if currentScore >= minbestScore:
                    minbestScore = currentScore
                    if minbestScore == 100000:
                        checkmate_indexes.append(index)
                    bestIndex = index
            else:
                if currentScore <= maxbestScore:
                    maxbestScore = currentScore
                    if maxbestScore == -100000:
                        checkmate_indexes.append(index)
                    bestIndex = index

        if len(checkmate_indexes) > 0:
            shortestCheckmate = math.inf
            checkmateIndex = -1
            for winning_index in checkmate_indexes:
                best_path = scores[winning_index][-1]
                if len(best_path) < shortestCheckmate:
                    checkmateIndex = winning_index
                    shortestCheckmate = len(best_path)
            bestIndex = checkmateIndex
        bestMove = scores[bestIndex]
        bestPath = bestMove[-1]
        self.__nodeCount = 0
        piece = self.__Board[bestMove[0]][bestMove[1]]
        if len(scores[index]) == 7:
            previousBestScore = scores[index][5]
        else:
            previousBestScore  = scores[index][4]
        self.__moveManager.SetPreviousBestMoveScore(previousBestScore)
        other_piece_moves = self.__moveManager.GetOtherPieceMoves(piece,bestMove[2],bestMove[3],current_colour,self.__gameState)
        if self.__Board[bestMove[2]][bestMove[3]] != None:
            #if capture
            captured_piece = self.__Board[bestMove[2]][bestMove[3]]
            isCapture = True
        else:
            captured_piece = None #always orient to white?
            isCapture = False
        #update the board as necessary depending on the move
        self.__boardManager.RemoveFromList(captured_piece)
        initialrookrank,initialrookfile,finalrookrank,finalrookfile = self.__moveManager.MoveRookCastle(bestMove[0],bestMove[1],bestMove[3],current_colour,self.__gameState)
        if isinstance(self.__Board[bestMove[0]][bestMove[1]],Pawn) or self.__Board[bestMove[2]][bestMove[3]] != None:
            #update the move counter as necessary
            self.__moveManager.ResetMoveCounter()
        else:
            self.__moveManager.IncreaseMoveCounter()
        if (isinstance(piece,King) or isinstance(piece,Rook)):
            #set has moved status so can ensure only valid castling done
            piece.SetHasMoved(True)
        deletedpiece = self.__moveManager.EnPassantMove(bestMove[0],bestMove[1],bestMove[2],bestMove[3],captured_piece,False)
        if captured_piece != None:
          isCapture = True
        else:
          isCapture = False
        if len(bestMove) == 7:
           hasPromoted,pawn,promoted = self.__moveManager.PawnPromotion(bestMove[0],bestMove[1],bestMove[2],bestMove[3],bestMove[4],current_colour,True,self.__gameState,captured_piece)
        else:
           hasPromoted = False
           pawn = None
           promoted = None
        if hasPromoted == True or not deletedpiece is None:
            #update and add to the move list as necessary
            if current_colour == 'W':
              isCheck = self.__boardManager.CheckSquareAttacked('B',False,True,self.__getPossibleMoves,self.__gameState,self.__inspectSquare)
            else:
              isCheck = self.__boardManager.CheckSquareAttacked('W',False,True,self.__getPossibleMoves,self.__gameState,self.__inspectSquare)
            if hasPromoted == True:
               self.__moveManager.AddToMoveList([bestMove[0],bestMove[1],bestMove[2],bestMove[3],isCheck,isCapture,piece.GetNotation(),other_piece_moves])
            elif not deletedpiece is None:
               self.__moveManager.AddToMoveList([bestMove[0],bestMove[1],bestMove[2],bestMove[3],isCheck,True,piece.GetNotation(),other_piece_moves])
            if current_colour == 'W':
               self.__userInterface.PlayMove('B')
            else:
               self.__userInterface.PlayMove('W')
            return False,self.__ai_colour,False,False

        self.__boardManager.UpdateBoard([bestMove[0],bestMove[1]],[bestMove[2],bestMove[3]])
        piece.SetLocation(bestMove[2],bestMove[3])
        #see if it's a check so can know that for creating chess move notation later
        if current_colour == 'W':
           isCheck = self.__boardManager.CheckSquareAttacked('B',False,True,self.__getPossibleMoves,self.__gameState,self.__inspectSquare)
        else:
           isCheck = self.__boardManager.CheckSquareAttacked('W',False,True,self.__getPossibleMoves,self.__gameState,self.__inspectSquare)
        self.__moveManager.AddToMoveList([bestMove[0],bestMove[1],bestMove[2],bestMove[3],isCheck,isCapture,piece.GetNotation(),other_piece_moves])
        self.__moveManager.SetLastMove([bestMove[0],bestMove[1],bestMove[2],bestMove[3],piece,captured_piece])
        #update UI
        if current_colour == 'W':
            self.__userInterface.PlayMove('B')
        else:
            self.__userInterface.PlayMove('W')
        end_time = time.perf_counter()
        return False,current_colour,False,False
    
