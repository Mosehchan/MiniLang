	.file	"minilang_backend.c"
	.text
	.section .rdata,"dr"
.LC5:
	.ascii "%g\12\0"
	.text
	.globl	main
	.def	main;	.scl	2;	.type	32;	.endef
	.seh_proc	main
main:
	pushq	%rbp
	.seh_pushreg	%rbp
	movq	%rsp, %rbp
	.seh_setframe	%rbp, 0
	subq	$112, %rsp
	.seh_stackalloc	112
	.seh_endprologue
	call	__main
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -8(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -24(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -32(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -40(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -48(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -56(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -64(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -16(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -72(%rbp)
	movsd	.LC1(%rip), %xmm0
	movsd	%xmm0, -8(%rbp)
	movsd	.LC2(%rip), %xmm0
	movsd	%xmm0, -24(%rbp)
	movsd	.LC3(%rip), %xmm0
	movsd	%xmm0, -32(%rbp)
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -40(%rbp)
	movsd	.LC1(%rip), %xmm0
	movsd	%xmm0, -48(%rbp)
	movsd	.LC4(%rip), %xmm0
	movsd	%xmm0, -56(%rbp)
	movsd	.LC4(%rip), %xmm0
	movsd	%xmm0, -40(%rbp)
	movsd	-40(%rbp), %xmm0
	movq	-40(%rbp), %rdx
	leaq	.LC5(%rip), %rax
	movapd	%xmm0, %xmm1
	movq	%rax, %rcx
	call	printf
	movsd	.LC6(%rip), %xmm0
	movsd	%xmm0, -64(%rbp)
	pxor	%xmm0, %xmm0
	ucomisd	-64(%rbp), %xmm0
	jp	.L2
	pxor	%xmm0, %xmm0
	ucomisd	-64(%rbp), %xmm0
	je	.L16
.L2:
	movabsq	$4636737291354636288, %rax
	movq	%rax, %xmm0
	movq	%rax, %rdx
	leaq	.LC5(%rip), %rax
	movapd	%xmm0, %xmm1
	movq	%rax, %rcx
	call	printf
	jmp	.L6
.L16:
	nop
.L4:
	pxor	%xmm1, %xmm1
	movapd	%xmm1, %xmm0
	movq	%xmm1, %rdx
	leaq	.LC5(%rip), %rax
	movapd	%xmm0, %xmm1
	movq	%rax, %rcx
	call	printf
.L5:
.L6:
	movsd	-8(%rbp), %xmm0
	pxor	%xmm1, %xmm1
	comisd	%xmm1, %xmm0
	jbe	.L15
	movsd	.LC6(%rip), %xmm0
	movsd	%xmm0, -16(%rbp)
	jmp	.L9
.L15:
	pxor	%xmm0, %xmm0
	movsd	%xmm0, -16(%rbp)
.L9:
	pxor	%xmm0, %xmm0
	ucomisd	-16(%rbp), %xmm0
	jp	.L10
	pxor	%xmm0, %xmm0
	ucomisd	-16(%rbp), %xmm0
	je	.L17
.L10:
	movsd	-8(%rbp), %xmm0
	movsd	.LC6(%rip), %xmm1
	subsd	%xmm1, %xmm0
	movsd	%xmm0, -72(%rbp)
	movsd	-72(%rbp), %xmm0
	movsd	%xmm0, -8(%rbp)
	jmp	.L6
.L17:
	nop
.L12:
	movsd	-8(%rbp), %xmm0
	movq	-8(%rbp), %rdx
	leaq	.LC5(%rip), %rax
	movapd	%xmm0, %xmm1
	movq	%rax, %rcx
	call	printf
	movsd	-32(%rbp), %xmm0
	movq	-32(%rbp), %rdx
	leaq	.LC5(%rip), %rax
	movapd	%xmm0, %xmm1
	movq	%rax, %rcx
	call	printf
	movl	$0, %eax
	addq	$112, %rsp
	popq	%rbp
	ret
	.seh_endproc
	.section .rdata,"dr"
	.align 8
.LC1:
	.long	0
	.long	1076101120
	.align 8
.LC2:
	.long	0
	.long	1075052544
	.align 8
.LC3:
	.long	0
	.long	1074003968
	.align 8
.LC4:
	.long	0
	.long	1077149696
	.align 8
.LC6:
	.long	0
	.long	1072693248
	.def	__main;	.scl	2;	.type	32;	.endef
	.ident	"GCC: (Rev4, Built by MSYS2 project) 16.2.0"
	.def	printf;	.scl	2;	.type	32;	.endef
