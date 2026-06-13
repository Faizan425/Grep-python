import sys
import os
from pathlib import Path


captures = dict()
open_groups = []
capture_number = 1

#def get_full_number(pattern,pattern_index):
#    capture_group_number = pattern[pattern_index+2:]#skip the  slash and only take the number
#    group_num = ""
#    for x in capture_group_number:
#        if(x not in "0123456789"): #exit the loop when we stop encountering digits
#            break
#        group_num+=x
        #print(group_num)
#    return int(group_num)
def get_number_length(pattern, pattern_index):
    # Start looking IMMEDIATELY after the backslash
    counter = 0
    for x in pattern[pattern_index + 1:]:
        if x not in "0123456789":
            break
        counter += 1
    return counter
def find_the_closing_paren(pattern, pattern_index):
    counter = 1
    for x in range(pattern_index+1,len(pattern)):
        if(pattern[x] == "("):
            counter+=1
        elif(pattern[x] == ")"):
            counter -=1
        if(counter == 0):
            return x
    return -1
    
def pattern_type(pattern, pattern_index):
    if(pattern[pattern_index].isalpha() and pattern_index+1<len(pattern) and pattern[pattern_index+1] in "+*?"):
        if(pattern[pattern_index+1]=="+"):
            return(2,"match_one_or_more")
        elif(pattern[pattern_index+1]=="*"):
            return(2,"match_zero_or_more")
        else:
            return(2,"match_one_or_zero")
    elif(pattern[pattern_index].isalpha()):
        return (1,"match_character")
    elif(pattern[pattern_index]=="$"):
        return (1,"ending_anchor")
    elif(pattern[pattern_index]=="(" and "|" in pattern[pattern_index:]):
        end=pattern.find(")",pattern_index)
        if(end+1<len(pattern) and pattern[end+1] in "+*?"):
            if(pattern[end+1]=="+"):
                return(end-pattern_index+2,"match_one_or_more")
            elif(pattern[end+1]=="*"):
                return(end-pattern_index+2,"match_zero_or_more")
            else:
                return(end-pattern_index+2,"match_one_or_zero")
        return(end-pattern_index+1,"match_alternates")
    elif(pattern[pattern_index] == "("):
        end = find_the_closing_paren(pattern, pattern_index)
        if(end ==-1):
            return(0, None)
        if(end+1 < len(pattern) and (pattern[end+1] == "+" ) ):
            return(end -pattern_index+2, "match_one_or_more")
        elif(end+1 < len(pattern) and (pattern[end+1] == "*" )):
            return (end - pattern_index+2, "match_zero_or_more")
        return(1, "start_group")
    elif(pattern[pattern_index] == ")"):
        return(1, "end_group")
    
    
    elif (pattern[pattern_index]=="\\" and pattern_index+1<len(pattern) and pattern[pattern_index+1]=="d"):
        if(pattern_index+2<len(pattern) and pattern[pattern_index+2] in "+*?"):
            if(pattern[pattern_index+2]=="+"):
                return(3,"match_one_or_more")
            elif(pattern[pattern_index+2]=="*"):
                return(3,"match_zero_or_more")
            else:
                return(3,"match_one_or_zero")
        return (2, "match_digit")
    elif(pattern[pattern_index]=="\\" and pattern_index+1<len(pattern) and pattern[pattern_index+1]=="w"):
        if(pattern_index+2<len(pattern) and pattern[pattern_index+2] in "+*?"):
            if(pattern[pattern_index+2]=="+"):
                return(3,"match_one_or_more")
            elif(pattern[pattern_index+2]=="*"):
                return(3,"match_zero_or_more")
            else:
                return(3,"match_one_or_zero")
        return (2,"match_char_class")
    elif(pattern[pattern_index] == "\\"):
        num_len = get_number_length(pattern, pattern_index)
        if num_len == 0:
            return (0, None)
            
        # atom_len is 1 (for the '\') + the amount of digits we found
        return (1 + num_len, "match_capture_group")
    elif(pattern[pattern_index]=="."):
        if(pattern_index+1<len(pattern) and pattern[pattern_index+1] in "+*?"):
            if(pattern[pattern_index+1]=="+"):
                return(2,"match_one_or_more")
            elif(pattern[pattern_index+1]=="*"):
                return(2,"match_zero_or_more")
            else:
                return(2,"match_one_or_zero")
        return (1,"match_anything")
    elif(pattern[pattern_index]=="[" and pattern_index+1<len(pattern) and pattern[pattern_index+1]=="^"):
        end = pattern.find("]",pattern_index)
        if(end+1<len(pattern) and pattern[end+1] in "+*?"):
            if(pattern[end+1]=="+"):
                return(end-pattern_index+2,"match_one_or_more")
            elif(pattern[end+1]=="*"):
                return(end-pattern_index+2,"match_zero_or_more")
            else:
                return(end-pattern_index+2,"match_one_or_zero")
        if(end==-1):
            return (0,None)
        else:
            return(end-pattern_index+1,"negative_groups")
    elif(pattern[pattern_index]=="[" ):
        end=pattern.find("]",pattern_index)
        if(end+1<len(pattern) and pattern[end+1] in "+*?"):
            if(pattern[end+1]=="+"):
                return(end-pattern_index+2,"match_one_or_more")
            elif(pattern[end+1]=="*"):
                return(end-pattern_index+2,"match_zero_or_more")
            else:
                return(end-pattern_index+2,"match_one_or_zero")
        if end==-1:
            return (0,None)
        else:
            return(end-pattern_index+1,"positive_groups")
    else:
        return(1,"match_character")

def positive_capture_group(input_str, input_index,capture_group):
    if(input_str[input_index] in capture_group):
        return 1
    return -1
def negative_capture_group(input_str,input_index, capture_group):
    if(input_str[input_index] not in capture_group):
        return 1
    return -1

def match_char(pattern,pattern_index, input_str):
    if(pattern[pattern_index]==input_str):
        return 1
    return -1
def match_digit(input_str,index):
    if(input_str[index] in "0123456789"):
        return 1
    return -1
def match_char_class(input_str, index):
    if(input_str[index].isalnum() or input_str[index]=="_"):
        return 1
    return -1
def match(pattern,pattern_index,input_str,input_index):
    # 1. DECLARE GLOBALS
    global capture_number, captures, open_groups
    
    # 2. TAKE A SNAPSHOT OF THE PAST
    initial_capture_number = capture_number
    initial_captures = captures.copy()
    initial_open_groups = open_groups.copy()
    atom_len=0
    matched=0
    match_type=""
    while((pattern_index<len(pattern)) and (input_index<len(input_str))): #changed from <=
        (atom_len,match_type)=pattern_type(pattern,pattern_index)
        if(match_type=="match_character"):
            if((matched:=match_char(pattern,pattern_index,input_str[input_index]))!=-1):
                pattern_index+=atom_len
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="match_digit"):
            if((matched:=match_digit(input_str,input_index))!=-1):
                pattern_index+=atom_len
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="match_char_class"):
            if((matched:=match_char_class(input_str,input_index))!=-1):
                pattern_index+=atom_len
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="match_alternates"):
            options=pattern[pattern_index+1:pattern_index+atom_len-1]#skip "(" and ")"
            options=options.split("|")
            found=False
            
            # 1. Claim a group ID for this alternation (since (a|b) is technically a capture group)
            #global capture_number
            my_group_id = capture_number
            capture_number += 1
            
            for x in options:
                # 2. Check for != -1 and capture the absolute index returned
                matched_index = match(x, 0, input_str, input_index)
                
                if matched_index != -1:
                    found = True
                    
                    # 3. Store the actual consumed text in the dictionary
                    captures[my_group_id] = input_str[input_index : matched_index]
                    
                    # 4. Advance using the absolute index, NOT len(x)
                    input_index = matched_index
                    pattern_index += atom_len
                    
                    # Stop checking other options!
                    break 
                    
            if not found:
                # 5. If no options matched, break. 
                # Your excellent fallback logic at the bottom of the function 
                # will naturally reset `capture_number` and return -1.
                break
        #elif(match_type=="match_alternates"):
         #   options=pattern[pattern_index+1:pattern_index+atom_len-1]#skip "(" and ")"
          #  options=options.split("|")
           # found=False
            #for x in options:
             #   if(match(x,0,input_str,input_index)):
              #      found=True
               #     captures  = [input_str[input_index:len(x)]] + captures #capturing to be able to use as a capture group 
                #    # input_index+=len(options)
                 #   input_index +=len(x)
                  #  pattern_index+=atom_len
            #if(not(found)):
                #return -1
             #   break
        #elif(match_type=="begin_group"):
         #   captures[capture_counter][0]=input_index
          #  sub_pattern=pattern[pattern_index:pattern_index+atom_len-1]
           # match(pattern,pattern_index,input_str,input_index,captures,True)
            #capture_counter+=1
        # elif match_type == "begin_group":
#         # 1. Identify the group ID. 
#         # (Simple hack: assume strictly nested 1, 2, 3... or just use 1 for now if single group)
#         # To do this properly requires parsing, but let's assume we are capturing into \1.
#         current_group_id = 1 

#         # 2. Extract INNER pattern
#         # pattern_type returned atom_len which covers (...)
#         # So we strip first and last char
#         inner_pattern = pattern[pattern_index+1 : pattern_index+atom_len-1]
        
#         # 3. RECURSE: Match the INSIDE content
#         # We need a way to know how much the inside consumed. 
#         # Since 'match' returns 0 or 1, we might need 'greedy_match' logic here 
#         # or modify match to return length.
#         # IF using your current greedy_match structure:
        
#         consumed = match(inner_pattern,0,input_str,input_index,captures) # Pass captures!
        
#         if consumed != -1:
#             # 4. CAPTURE THE RESULT
#             start = input_index
#             end = input_index + consumed
#             captured_text = input_str[start:end]
            
#             # Store it!
#             captures[current_group_id] = captured_text
            
#             # Advance
#             pattern_index += atom_len
#             input_index += consumed
#         else:
#             return 0
        elif(match_type=="match_anything"):
            if(input_index<len(input_str)):
                pattern_index+=atom_len
                #if(capture):
                    #captures[capture_counter][1]=input_index+1
                input_index+=1
            else:
                #return -1
                break
        elif(match_type=="match_one_or_more"):
            if((matched:=greedy_match(pattern, pattern_index,input_str, input_index,pattern[pattern_index:pattern_index+atom_len-1],match_type,atom_len))!=-1):
                pattern_index+=atom_len
                #if(capture):
                    #captures[capture_counter][1]=input_index+matched
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="match_zero_or_more"):
            if((matched:=greedy_match(pattern, pattern_index,input_str, input_index,pattern[pattern_index:pattern_index+atom_len-1],match_type,atom_len))!=-1):
                pattern_index+=atom_len
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="match_zero_or_one"):
            if((matched:=one_zero_match(pattern, pattern_index,input_str, input_index,pattern[pattern_index:pattern_index+atom_len-1],match_type,atom_len))>=0):
                pattern_index+=atom_len
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="positive_groups"):
            #end=atom_len
            #atom_len=atom_len-pattern_index+1
            capture_group=pattern[pattern_index+1:pattern_index+atom_len-1] 
            if((matched:=positive_capture_group(input_str,input_index,capture_group))!=-1):
                pattern_index+=atom_len
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="negative_groups"):
            #end=atom_len
            #atom_len=atom_len-pattern_index+1
            capture_group=pattern[pattern_index+2:pattern_index+atom_len-1]
            if((matched:=negative_capture_group(input_str,input_index,capture_group))!=-1):
                pattern_index+=atom_len
                input_index+=matched
            else:
                #return -1
                break
        elif(match_type=="ending_anchor"):
            if(input_index==len(input_str)):
                pattern_index+=atom_len
            else:
                #return -1
                break
        elif(match_type == "start_group"):
            my_group_id = capture_number
            capture_number += 1
            # Record that this ID started at the current index
            open_groups.append((my_group_id, input_index)) 
            pattern_index += atom_len
            
        elif(match_type == "end_group"):
            if len(open_groups) > 0:
                # Close the most recent open group
                my_group_id, start_idx = open_groups.pop() 
                captures[my_group_id] = input_str[start_idx : input_index]
            pattern_index += atom_len
        #elif(match_type == "capture_group"):
        #    #global capture_number
        #    my_group_id = capture_number
        #    capture_number += 1
        #    
        #    temp_pattern = pattern[pattern_index+1 : find_the_closing_paren(pattern, pattern_index)]
        #    capture_index = match(temp_pattern, 0, input_str, input_index)
        #    
        #    if(capture_index != -1):
        #        captures[my_group_id] = input_str[input_index : capture_index]
        #        input_index = capture_index
        #        pattern_index += atom_len
        #        print(captures)
        #    else:
        #        capture_number = my_group_id # Simple Rollback
        #        #return -1
        #        break


        elif(match_type == "match_capture_group"):
            # We know exactly how long the atom is. 
            # Skip the '\' (+1), and slice up to atom_len.
            capture_group_number = pattern[pattern_index+1 : pattern_index+atom_len]
            group_num = int(capture_group_number)
            
            if group_num not in captures:
                break # Or return -1 depending on your loop
            elif ((matched := match(captures[group_num], 0, input_str, input_index)) != -1): 
                input_index += matched
                pattern_index += atom_len
            else:
                break # Or return -1
        elif(match_type==None):
            #return -1
            break
    if(pattern_index>=len(pattern)):
        return input_index
    else:
        #print("herey")
        #capture_number = initial_capture_number
        #return -1
        capture_number = initial_capture_number
        captures = initial_captures
        open_groups = initial_open_groups
        return -1


def one_zero_match(pattern,pattern_index,input_str, input_index,pattern_to_match,type_match,atom_len):
    temp_pattern_index=0
    temp_input_index=input_index
    counter=0
    matched_stack=[]
    single_character=["match_character","match_digit","match_char_class","match_anything","positive_groups","negative_groups"]
    (_, type_match) = pattern_type(pattern_to_match,0)
    if(type_match in  single_character):
        if(match(pattern_to_match,temp_pattern_index,input_str,temp_input_index)!=-1):
            counter+=1
        if(not(match(pattern,pattern_index+atom_len,input_str,temp_input_index)!=-1)):
            counter=0
    elif(type_match=="match_alternates"):
        options=pattern[temp_pattern_index+1:temp_pattern_index+atom_len-1]#skip "(" and ")"
        options=options.split("|")
        a=len(input_str)
        for x in options:
            if(match(x,0,input_str,temp_input_index)!=-1):
                matched_stack=[x]+matched_stack
                counter+=len(x)
                temp_input_index+=len(x)
                break
        if(not(match(pattern,pattern_index+atom_len,input_str,temp_input_index)!=-1)):
            counter-=len(matched_stack[0])
            del(matched_stack)
    
          #del(matched_stack)
    return counter
# def recursive_matcher(pattern,pattern_index,input_str, temp_input_index,pattern_to_match,type_match,atom_len,matched_stack,options):
#     finished_matching=False
#     while(temp_input_index<len(input_str)):
#         for i in range(len(options)):
#             if(finished_matching):
#                 return (finished_matching,matched_stack)
#             if(match(options[i],0,input_str,temp_input_index)):
#                  matched_stack=[options[i]]+matched_stack
#                 (finished_matching,matched_stack)=recursive_matcher(pattern,pattern_index,input_str,temp_input_index+len(options[i]),pattern_to_match,type_match,atom_len,matched_stack,options)
#             elif(match(pattern,pattern_index+atom_len,input_str,temp_input_index)):
#                 return (True,matched_stack)
#             else:
#                 if(i==len(options)-1):
#                     del(matched_stack[-1])
#                     return (finished_matching,matched_stack)
#                 else:
#                     continue
#         return (finished_matching,matched_stack)
#     if(match(pattern,pattern_index+atom_len,temp_input_index)):
#         del(matched_stack[-1])
#         return (finished_matching,matched_stack)
#     else:
#         finished_matching=True
#         return(finished_matching,matched_stack)
def recursive_matcher(pattern, pattern_index, input_str, temp_input_index, options, atom_len):
    # 1. LOOP: Try to consume more options (Greedy Approach)
    for i in range(len(options)):
        # Check if option matches
        if (match(options[i], 0, input_str, temp_input_index)!=-1):
            
            # RECURSE: Try to continue matching from new position
            # Note: We don't return immediately! We wait to see if it succeeds.
            consumed_len = len(options[i])
            result = recursive_matcher(pattern, pattern_index, input_str, 
                                     temp_input_index + consumed_len, 
                                     options, atom_len)
            
            # If recursion found a valid path, BUBBLE UP success
            if result[0] == True:
                return result

    # 2. STOPPING CONDITION: (The "Elif" moved here)
    # If we are here, it means either:
    # A. No options matched.
    # B. Options matched, but those paths led to dead ends (Backtracking).
    
    # So now we check: Can we stop matching options and satisfy the FUTURE pattern?
    
    # 'pattern_index + atom_len' is the index of the rest of the regex
    if match(pattern, pattern_index + atom_len, input_str, temp_input_index):
        # Success! We stopped here, and the rest matched.
        return (True, []) # We don't need the stack for logic, just True/False
        
    # 3. FAILURE
    return (False, [])

def greedy_match(pattern,pattern_index,input_str, input_index,pattern_to_match,type_match,atom_len):
    global capture_number  # <--- CRITICAL
    #print("here")
    temp_pattern_index=0
    temp_input_index=input_index
    counter=0
    matched_stack=[]
    min_limit = 1 if type_match == "match_one_or_more" else 0
    single_character=["match_character","match_digit","match_char_class","match_anything","positive_groups","negative_groups"]
    (_, type_match) = pattern_type(pattern_to_match,0)
    if(type_match in  single_character):
        while(match(pattern_to_match,0,input_str,temp_input_index)!=-1):
            counter+=1
            temp_input_index+=1
            #print("matchede")
        #print("hereo")
        #print(pattern[:pattern_index+atom_len])
        while(not(match(pattern,pattern_index+atom_len,input_str,temp_input_index)!=-1)):
            counter-=1  #must backtrack incase future matches don't work
            temp_input_index-=1
            #print("unmathced")
            if(counter<min_limit):
                #print("failed")
                return -1
            #else:
             #   return counter
        return counter
    elif(type_match=="match_alternates"):
        options=pattern[pattern_index+1:pattern_index+atom_len-1]#skip "(" and ")"
        options=options.split("|")
        a=len(input_str)
        match_occured=False
        #while(temp_input_index<a):
         #   for x in options:
          #      if(match(x,0,input_str,temp_input_index)):
           #         matched_stack=[x]+matched_stack
            #        counter+=len(x)
             #       temp_input_index+=len(x)
              #      match_occured=True
               #     break
            #if(match_occured):
             #   match_occured=False
            #else:
             #   break
        (_,matched_stack)=recursive_matcher(pattern,pattern_index,input_str, input_index,pattern_to_match,type_match,atom_len,matched_stack,options)
        counter=0
        for x in matched_stack:
            counter+=len(x)
        if(counter<min_limit):
            return -1
        else:
            return counter
    else: # removed elif(type_match == "capture_group")
        matched_stack = [] # Use this to remember how much to backtrack
        # 1. Greedy Phase: Consume as many repetitions of the group as possible
        while True:
            saved_capture = capture_number
            new_index = match(pattern_to_match, 0, input_str, temp_input_index)
            capture_number = saved_capture # RESTORE ID SO IT REUSES IT!
            if new_index != -1:
                # Calculate how much input this specific repetition consumed
                consumed_len = new_index - temp_input_index
                if(consumed_len == 0):
                    break
                matched_stack.append(consumed_len)
                print(matched_stack)
                temp_input_index = new_index # Move forward
                counter += 1
            else:
                break
                
        # 2. Backtrack Phase: Check future, and step back if necessary
        while match(pattern, pattern_index + atom_len, input_str, temp_input_index) == -1:
            if counter < min_limit:
                return -1
            
            # Pop the last match length to step backwards exactly that amount
            temp_input_index -= matched_stack.pop()
            counter -= 1
            #print(matched_stack)
            
        # 3. Success: Return the total characters consumed by all valid repetitions
        return sum(matched_stack) if counter > 0 else 0
    return counter
        

def search(pattern, input_str):
    global capture_number, captures, open_groups
    pattern_index=0
    input_index=0
    if(len(pattern)>0 and pattern[pattern_index]=="^"):
        capture_number = 1
        captures.clear()
        open_groups.clear()
        return(match(pattern, pattern_index+1,input_str,0))
    else :
        for i in range(len(input_str) + 1):
            capture_number = 1
            captures.clear()
            open_groups.clear()
            if(match(pattern, pattern_index,input_str,i)!= -1):
                return 1
        return 0
    

def read_file(filename):
    try:
        l=[]
        with open(filename,"r") as f:
            all_lines_list=f.readlines()
            for line in all_lines_list:
                if(search(pattern,line)):
                    l.append(line)
    except FileNotFoundError:
        print(f"grep: {filename}: No such file or directory", file=sys.stderr)
    finally:
        return l



if __name__=="__main__":
    script_name=sys.argv[0]
    arguments= sys.argv[1:]
    recurse=False
    if(len(arguments)<2):
        print("Error: Atleast 2 arguments required")
        sys.exit(-1)
    if(arguments[0]!="-E"):
        print("Error: -E token is required")
        sys.exit(-1)
    elif(arguments[0]=="-r" and arguments[1]=="-E"):
        pattern=arguments[2]
        recurse=True
    else:
        pattern=arguments[1:2]
        pattern=pattern[0]
    if(len(arguments)>=3):
        found_any_match=False
        if(not(recurse)):
            if(len(arguments)==3):
                filename=arguments[2:3]
                filename=filename[0]
                l=read_file(filename)
                if(len(l)>0):
                    found_any_match=True
                for line in l:
                    print(line,end="")
            else:
                filenames=arguments[2:]
                for x in filenames:
                    l=read_file(x)
                    if(len(l)>0):
                        found_any_match=True
                    for line in l:
                        print(f"{x}:{line}",end="")
        else:
            dirs=arguments[3:]
            files=[]
            while(len(dirs)>0):
                current_dir=dirs.pop(0)
                try:
                    children=os.listdir(current_dir)
                    for child in children:
                        fullpath=os.path.join(current_dir,child)
                        if os.path.isfile(fullpath):
                            files.append(fullpath)
                        elif os.path.isdir(fullpath):
                            dirs.append(fullpath)
                except PermissionError:
                    pass
            for file in files:
                l=read_file(file)
                if(len(l)>0):
                    found_any_match=True
                for line in l:
                    print(f"{file}:{line}",end="")
        if(found_any_match):
            sys.exit(0)
        else:
            sys.exit(1)
            
    else:
        input_str=input()
        if(search(pattern,input_str)):
            print("matched")
            sys.exit(0)
        else:
            sys.exit(1)
    #print(f"DEBUG: Input length is {len(input_str)}, content is '{input_str}'", file=sys.stderr)
    
