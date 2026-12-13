int g;
aa(x) int x;
{
	asm {
		move.w	8(A6),D0
		bpl.s	L1
		neg.w	D0
	L1:
	}
}
bb(a,b) int a,b;
{
	asm {
		move.w	8(A6),D0
		cmp.w	10(A6),D0
		blt.s	L2
		move.w	10(A6),D0
	L2:
	}
}
cc(a,b) int a,b;
{
	asm {
		move.w	8(A6),D0
		cmp.w	10(A6),D0
		bgt.s	L3
		move.w	10(A6),D0
	L3:
	}
}
main(){ g = aa(g)+bb(g,g)+cc(g,g); return 0; }
