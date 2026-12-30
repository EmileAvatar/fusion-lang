"""
Control Flow Validator for Fusion Programming Language

This module validates control flow semantics:
- Non-void functions must return on all code paths
- Unreachable code detection (warnings)
- Break/continue only allowed inside loops
- Loop/if conditions must be boolean type
"""

from typing import List, Optional, Tuple
from src.parser.ast_nodes import *
from src.semantic.type_checker import TypeChecker
from src.utils.deep import all_of  # a walk that recurses - no C limit (HP.10)


class SemanticError(Exception):
    """Semantic analysis error with source location."""

    def __init__(self, message: str, location: SourceLocation):
        self.message = message
        self.location = location
        super().__init__(f"{message} at {location}")


class ControlFlowValidator:
    """Validates control flow semantics in Fusion programs."""

    def __init__(self):
        self.errors: List[SemanticError] = []
        self.warnings: List[SemanticError] = []
        self.in_loop: int = 0  # Loop nesting depth
        self.loop_labels: list = []   # the labels of the loops around (Task 56.3), innermost last
        self.in_check: int = 0        # inside a check's block, not in a loop of its own (56.4)
        self.used_labels: set = set()
        self.current_function_return_type: Optional[TypeNode] = None

    def validate_program(self, program: ProgramNode, type_checker: TypeChecker) -> Tuple[List[SemanticError], List[SemanticError]]:
        """Validate control flow in entire program.

        Args:
            program: The program AST root node
            type_checker: Type checker instance for condition validation

        Returns:
            Tuple of (errors, warnings)
        """
        self.errors = []
        self.warnings = []

        for decl in program.declarations:
            if isinstance(decl, FunctionDecl):
                self.validate_function(decl, type_checker)

        return self.errors, self.warnings

    def validate_function(self, func: FunctionDecl, type_checker: TypeChecker) -> None:
        """Validate control flow in a function.

        Args:
            func: Function declaration node
            type_checker: Type checker instance
        """
        self.current_function_return_type = func.return_type

        if func.body:
            # Check return paths
            returns = self.check_returns(func.body)

            # Non-void functions must return on all paths
            if self.get_type_name(func.return_type) != 'void' and not returns:
                self.errors.append(SemanticError(
                    f"Function '{func.name}' must return {self.format_type(func.return_type)} on all code paths",
                    func.location
                ))

            # Check for unreachable code
            self.check_unreachable_code(func.body)

            # Validate break/continue usage
            self.validate_statement(func.body)

            # Validate condition types
            self.validate_conditions(func.body, type_checker)

        self.current_function_return_type = None

    # ========================================================================
    # Return Path Analysis
    # ========================================================================

    def check_returns(self, stmt: ASTNode) -> bool:
        """Check if a statement always returns.

        Args:
            stmt: Statement node to check

        Returns:
            True if all code paths return, False otherwise
        """
        if isinstance(stmt, ReturnStmt):
            return True

        elif isinstance(stmt, BlockStmt):
            # Block returns if any statement returns
            for s in stmt.statements:
                if self.check_returns(s):
                    return True
            return False

        elif isinstance(stmt, IfStmt):
            # If returns only if both branches return
            if stmt.else_branch:
                then_returns = self.check_returns(stmt.then_branch)
                else_returns = self.check_returns(stmt.else_branch)
                return then_returns and else_returns
            return False

        elif isinstance(stmt, ThrowStmt):
            return True    # the function ends here too (Task 26.3)

        elif isinstance(stmt, UncheckedStmt):
            return self.check_returns(stmt.body)     # Task 27.2d

        elif isinstance(stmt, TryStmt):
            # The finally returns, or the body does and so does the catch (Task 26.3)
            if stmt.finally_body is not None and self.check_returns(stmt.finally_body):
                return True
            return self.check_returns(stmt.body) and all_of(
                self.check_returns(c.body) for c in stmt.catches)

        elif isinstance(stmt, MatchStmt):
            # Every case returns, and some case always runs (Task 25.3)
            bodies = [c.body for c in stmt.cases] + ([stmt.else_body] if stmt.else_body else [])
            return getattr(stmt, 'exhaustive', False) and all_of(self.check_returns(b) for b in bodies)

        elif isinstance(stmt, WhileStmt):
            # A `loop` returns when nothing ends it but a return (61.2): no break of its own, no check - past
            # loopLimit it stops with a LoopLimitError, never falls through. Other while loops might not run
            if getattr(stmt, 'is_loop', False):
                from .loop_rules import falls_out
                return not falls_out(stmt)
            return False

        elif isinstance(stmt, ForStmt):
            # For loops don't guarantee return (might not execute)
            return False

        else:
            return False

    # ========================================================================
    # Unreachable Code Detection
    # ========================================================================

    def check_unreachable_code(self, stmt: ASTNode) -> None:
        """Detect unreachable code after return/break/continue.

        Args:
            stmt: Statement node to check
        """
        if isinstance(stmt, BlockStmt):
            found_terminal = False
            for i, s in enumerate(stmt.statements):
                if found_terminal:
                    # Code after return/break/continue
                    self.warnings.append(SemanticError(
                        "Unreachable code detected",
                        s.location
                    ))
                    break  # Only warn once per block

                if self.is_terminal_statement(s):
                    found_terminal = True

                # Recursively check nested statements
                self.check_unreachable_code(s)

        elif isinstance(stmt, IfStmt):
            self.check_unreachable_code(stmt.then_branch)
            if stmt.else_branch:
                self.check_unreachable_code(stmt.else_branch)

        elif isinstance(stmt, MatchStmt):
            for body in self._match_bodies(stmt):
                self.check_unreachable_code(body)

        elif isinstance(stmt, (TryStmt, UncheckedStmt)):
            for body in self._try_bodies(stmt):
                self.check_unreachable_code(body)

        elif isinstance(stmt, WhileStmt):
            self.check_unreachable_code(stmt.body)

        elif isinstance(stmt, ForStmt):
            self.check_unreachable_code(stmt.body)

    def is_terminal_statement(self, stmt: ASTNode) -> bool:
        """Check if statement terminates execution (return/break/continue).

        Args:
            stmt: Statement node to check

        Returns:
            True if statement terminates execution
        """
        return isinstance(stmt, (ReturnStmt, BreakStmt, ContinueStmt, ThrowStmt))

    # ========================================================================
    # Break/Continue Validation
    # ========================================================================

    def _check_label(self, stmt, word: str) -> None:
        """`break outer` / `continue outer` (Task 56.3, D.219): a loop around it has that label."""
        label = getattr(stmt, 'label', None)
        if label is None:
            return
        if label not in self.loop_labels:
            around = [l for l in self.loop_labels if l]
            known = f" (the labels around it: {', '.join(around)})" if around else ""
            self.errors.append(SemanticError(
                f"No loop labelled '{label}' around this {word}{known}", stmt.location))
        else:
            self.used_labels.add(label)

    def validate_statement(self, stmt: ASTNode) -> None:
        """Validate break/continue usage in a statement.

        Args:
            stmt: Statement node to validate
        """
        if isinstance(stmt, BreakStmt) and stmt.exit_loop:          # `exit loop` - a check's (56.4, D.215)
            if self.in_check == 0:
                self.errors.append(SemanticError(
                    "'exit loop' belongs in a loop's check - in the body, write 'break'", stmt.location))
            self._check_label(stmt, 'exit loop')
        elif isinstance(stmt, BreakStmt) and stmt.generated:
            pass
        elif isinstance(stmt, (BreakStmt, ContinueStmt)) and self.in_check:
            word = 'break' if isinstance(stmt, BreakStmt) else 'continue'
            self.errors.append(SemanticError(
                f"'{word}' can't be in a check - a check with a condition ends the loop by itself; "
                f"'exit loop outer' leaves an outer one (D.215)", stmt.location))
        elif isinstance(stmt, BreakStmt):
            if self.in_loop == 0 and getattr(self, 'in_match', 0) == 0:   # a match too (30.12)
                self.errors.append(SemanticError(
                    "Break statement outside loop",
                    stmt.location
                ))
            self._check_label(stmt, 'break')

        elif isinstance(stmt, ContinueStmt):
            if self.in_loop == 0:
                self.errors.append(SemanticError(
                    "Continue statement outside loop",
                    stmt.location
                ))
            self._check_label(stmt, 'continue')

        elif isinstance(stmt, (WhileStmt, ForStmt)):
            label = getattr(stmt, 'label', None)
            if label is not None and label in self.loop_labels:
                self.errors.append(SemanticError(
                    f"A loop around this one is labelled '{label}' already - give this one another name",
                    stmt.location))
            self.in_loop += 1
            self.loop_labels.append(label)
            checking, self.in_check = self.in_check, 0          # a loop inside a check is a loop of its own
            self.validate_statement(stmt.body)
            self.in_check = checking
            self.loop_labels.pop()
            self.in_loop -= 1
            if label is not None and label not in self.used_labels:
                self.errors.append(SemanticError(
                    f"The label '{label}' is never used - no 'break {label}' or 'continue {label}' (remove it)",
                    stmt.location))
            self.used_labels.discard(label)

        elif isinstance(stmt, BlockStmt):
            checking = getattr(stmt, 'check_body', False)
            self.in_check += checking
            for s in stmt.statements:
                self.validate_statement(s)
            self.in_check -= checking

        elif isinstance(stmt, IfStmt):
            self.validate_statement(stmt.then_branch)
            if stmt.else_branch:
                self.validate_statement(stmt.else_branch)

        elif isinstance(stmt, MatchStmt):
            # break ends the match; continue acts on the loop around it (Task 30.12)
            self.in_match = getattr(self, 'in_match', 0) + 1
            for body in self._match_bodies(stmt):
                self.validate_statement(body)
            self.in_match -= 1

        elif isinstance(stmt, (TryStmt, UncheckedStmt)):
            for body in self._try_bodies(stmt):
                self.validate_statement(body)

    @staticmethod
    def _try_bodies(stmt) -> list:
        if isinstance(stmt, UncheckedStmt):
            return [stmt.body]
        return [stmt.body] + [c.body for c in stmt.catches] + \
            ([stmt.finally_body] if stmt.finally_body is not None else [])

    @staticmethod
    def _match_bodies(stmt) -> list:
        return [c.body for c in stmt.cases] + ([stmt.else_body] if stmt.else_body else [])

    # ========================================================================
    # Condition Type Validation
    # ========================================================================

    def validate_conditions(self, stmt: ASTNode, type_checker: TypeChecker) -> None:
        """Ensure all conditions are boolean type.

        Runs after the main type-checking walk has already finished and unwound its
        scopes (see semantic_analyzer.py: validate_function is called after
        type_checker.visit(decl.body) completes), so re-visiting a condition here can't
        rely on the type checker's scope stack already being positioned correctly - it
        has to re-enter the right scope itself. Block scoping (Task 12.6) means a
        condition inside a loop or nested block may reference names (like a for loop's
        own variable) that only exist in that block's scope, not the function's - see
        stmt.scope, populated by NameResolver and reused the same way
        TypeChecker.visit_BlockStmt does. Falls back to no scope change when stmt.scope
        is unset (this method is also used to validate a program that never had
        NameResolver run over it - see the ControlFlowValidator unit tests), matching
        this method's prior behavior exactly.

        Args:
            stmt: Statement node to validate
            type_checker: Type checker instance
        """
        if isinstance(stmt, IfStmt):
            cond_type = type_checker.visit(stmt.condition)
            if not self.is_bool_type(cond_type):
                self.errors.append(SemanticError(
                    f"If condition must be bool, got {self.format_type(cond_type)}",
                    stmt.condition.location
                ))
            self.validate_conditions(stmt.then_branch, type_checker)
            if stmt.else_branch:
                self.validate_conditions(stmt.else_branch, type_checker)

        elif isinstance(stmt, WhileStmt):
            cond_type = type_checker.visit(stmt.condition)
            if not self.is_bool_type(cond_type):
                self.errors.append(SemanticError(
                    f"While condition must be bool, got {self.format_type(cond_type)}",
                    stmt.condition.location
                ))
            self.validate_conditions(stmt.body, type_checker)

        elif isinstance(stmt, ForStmt):
            # For loops don't have explicit conditions in MVP (just iterable), but the
            # loop variable's scope (stmt.scope) needs to be active for conditions nested
            # inside the body to resolve it.
            if stmt.scope is not None:
                type_checker.symbol_table.enter_existing_scope(stmt.scope)
                try:
                    self.validate_conditions(stmt.body, type_checker)
                finally:
                    type_checker.symbol_table.exit_scope()
            else:
                self.validate_conditions(stmt.body, type_checker)

        elif isinstance(stmt, MatchStmt):
            for body in self._match_bodies(stmt):
                self.validate_conditions(body, type_checker)

        elif isinstance(stmt, (TryStmt, UncheckedStmt)):
            for body in self._try_bodies(stmt):
                self.validate_conditions(body, type_checker)

        elif isinstance(stmt, BlockStmt):
            if stmt.scope is not None:
                type_checker.symbol_table.enter_existing_scope(stmt.scope)
                try:
                    for s in stmt.statements:
                        self.validate_conditions(s, type_checker)
                finally:
                    type_checker.symbol_table.exit_scope()
            else:
                for s in stmt.statements:
                    self.validate_conditions(s, type_checker)

    # ========================================================================
    # Helper Methods
    # ========================================================================

    def is_bool_type(self, type_node: TypeNode) -> bool:
        """Check if type is bool.

        Args:
            type_node: Type node to check

        Returns:
            True if type is bool
        """
        return isinstance(type_node, PrimitiveType) and type_node.name == 'bool'

    def get_type_name(self, type_node: TypeNode) -> str:
        """Get the name of a type node.

        Args:
            type_node: Type node

        Returns:
            Type name as string
        """
        if isinstance(type_node, PrimitiveType):
            return type_node.name
        elif isinstance(type_node, FunctionType):
            return "function"
        else:
            return "unknown"

    def format_type(self, type_node: TypeNode) -> str:
        """Format a type node for error messages.

        Args:
            type_node: Type node to format

        Returns:
            Formatted type string
        """
        if isinstance(type_node, PrimitiveType):
            return type_node.name
        elif isinstance(type_node, FunctionType):
            param_types = ", ".join([self.format_type(p) for p in type_node.param_types])
            return f"({param_types}) -> {self.format_type(type_node.return_type)}"
        else:
            return "unknown"
