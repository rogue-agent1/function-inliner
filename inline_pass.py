#!/usr/bin/env python3
"""inline_pass - Function inlining with size heuristics."""
import argparse, copy

class Func:
    def __init__(self,name,params,body,size=None):
        self.name,self.params,self.body=name,params,body
        self.size=size or len(body)
    def __repr__(self): return f"fn {self.name}({', '.join(self.params)}) [{self.size} instrs]"

class Instr:
    def __init__(self,op,dest=None,args=None):
        self.op,self.dest,self.args=op,dest,args or []
    def __repr__(self):
        if self.dest: return f"    {self.dest} = {self.op} {' '.join(str(a) for a in self.args)}"
        return f"    {self.op} {' '.join(str(a) for a in self.args)}"

def should_inline(func, call_count, max_size=5):
    if func.size <= max_size: return True
    if call_count == 1: return True
    if func.size <= 2: return True
    return False

def inline_call(func, args, dest, prefix):
    mapping=dict(zip(func.params,args))
    result=[]
    for i in func.body:
        new_args=[mapping.get(a,a) for a in i.args]
        new_dest=f"{prefix}_{i.dest}" if i.dest else None
        if i.dest: mapping[i.dest]=new_dest
        if i.op=="ret":
            if dest and new_args: result.append(Instr("copy",dest,new_args))
        else:
            result.append(Instr(i.op,new_dest,new_args))
    return result

def optimize(funcs, main_body):
    call_counts={f.name:0 for f in funcs}
    for i in main_body:
        if i.op=="call" and i.args and i.args[0] in call_counts: call_counts[i.args[0]]+=1
    func_map={f.name:f for f in funcs}
    result=[];inlined=0
    for i in main_body:
        if i.op=="call" and i.args[0] in func_map:
            func=func_map[i.args[0]]
            if should_inline(func,call_counts[func.name]):
                expanded=inline_call(func,i.args[1:],i.dest,f"_i{inlined}")
                result.extend(expanded);inlined+=1;continue
        result.append(i)
    return result,inlined

def main():
    p=argparse.ArgumentParser(description="Function inliner");args=p.parse_args()
    add_fn=Func("add",["a","b"],[Instr("add","r",["a","b"]),Instr("ret",None,["r"])])
    square_fn=Func("square",["x"],[Instr("mul","r",["x","x"]),Instr("ret",None,["r"])])
    big_fn=Func("big",["x"],[Instr("mul","t1",["x","x"]),Instr("add","t2",["t1","x"]),Instr("sub","t3",["t2","#1"]),Instr("mul","t4",["t3","t2"]),Instr("add","t5",["t4","t3"]),Instr("div","t6",["t5","#2"]),Instr("ret",None,["t6"])])
    main_body=[
        Instr("const","x",["#5"]),Instr("call","r1",["add","x","#3"]),
        Instr("call","r2",["square","r1"]),Instr("call","r3",["big","r2"]),
        Instr("ret",None,["r3"]),
    ]
    funcs=[add_fn,square_fn,big_fn]
    print("Functions:"); [print(f"  {f}") for f in funcs]
    print("\nBefore inlining:"); [print(i) for i in main_body]
    result,count=optimize(funcs,main_body)
    print(f"\nAfter inlining ({count} calls inlined):"); [print(i) for i in result]

if __name__=="__main__":
    main()
