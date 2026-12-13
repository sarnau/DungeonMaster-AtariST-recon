| Minimal TOS driver: Pexec a list of programs, write result marker, terminate.
| Command table is appended by mkdriver.py as: for each entry
|   .byte 1 ; progname,0 ; pascal-string cmdtail
| terminated by .byte 0
	.text
	.globl	start
start:
	move.l	4(%sp),%a5		| basepage
	move.l	12(%a5),%d0		| tlen
	add.l	20(%a5),%d0		| dlen
	add.l	28(%a5),%d0		| blen
	add.l	#0x600,%d0		| basepage + stack
	move.l	%d0,%d1
	add.l	%a5,%d1
	and.l	#-2,%d1
	move.l	%d1,%sp
	move.l	%d0,-(%sp)
	move.l	%a5,-(%sp)
	clr.w	-(%sp)
	move.w	#0x4a,-(%sp)		| Mshrink
	trap	#1
	lea	12(%sp),%sp

	moveq	#0,%d7			| last exit code
	lea	cmdtab(%pc),%a6
nextcmd:
	tst.b	(%a6)
	beq	alldone
	addq.l	#1,%a6
	move.l	%a6,%a3			| -> progname (NUL terminated)
1:	tst.b	(%a6)+
	bne	1b
	move.l	%a6,%a4			| -> pascal cmdtail
	moveq	#0,%d0
	move.b	(%a6),%d0
	lea	1(%a6,%d0.l),%a6	| advance past tail

	clr.l	-(%sp)			| env = NULL
	move.l	%a4,-(%sp)		| cmdtail
	move.l	%a3,-(%sp)		| progname
	clr.w	-(%sp)			| mode 0 = load & go
	move.w	#0x4b,-(%sp)		| Pexec
	trap	#1
	lea	16(%sp),%sp
	move.l	%d0,%d7
	tst.l	%d7
	bne	alldone			| stop on first failure
	bra	nextcmd

alldone:
	| Fcreate("C:\DONE", 0)
	clr.w	-(%sp)
	pea	donename(%pc)
	move.w	#0x3c,-(%sp)
	trap	#1
	addq.l	#8,%sp
	move.w	%d0,%d6			| handle
	tst.w	%d6
	bmi	quit
	| write the 4-byte exit code
	lea	codebuf(%pc),%a0
	move.l	%d7,(%a0)
	pea	codebuf(%pc)
	move.l	#4,-(%sp)
	move.w	%d6,-(%sp)
	move.w	#0x40,-(%sp)		| Fwrite
	trap	#1
	lea	12(%sp),%sp
	move.w	%d6,-(%sp)
	move.w	#0x3e,-(%sp)		| Fclose
	trap	#1
	addq.l	#4,%sp
quit:
	move.w	#0,-(%sp)
	move.w	#0x4c,-(%sp)		| Pterm
	trap	#1

donename:
	.asciz	"C:\\DONE"
	.even
codebuf:
	.long	0
	.even
cmdtab:
