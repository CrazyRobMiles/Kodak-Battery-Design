"""Small construction graph over the supported Part solid operations.

This is a project-local recipe evaluator, not an emulation of FreeCAD's
document/expression API. Expressions are fixed source arithmetic; user
parameter JSON supplies finite numbers only. Graph edits finish before
solid evaluation, so the R7 cavity/spigot dependencies remain explicit.
"""
import ast
import re
from types import SimpleNamespace
import FreeCAD as App
import Part


class GeometryGraph:
    def __init__(self, parameters):
        self.parameters = SimpleNamespace(**parameters)
        self.nodes = {}

    def number(self, expression):
        source = re.sub(r'\s*mm\b', '', expression)
        tree = ast.parse(source, mode='eval')
        allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
                   ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd,
                   ast.Attribute, ast.Name, ast.Load)
        for node in ast.walk(tree):
            if not isinstance(node, allowed):
                raise ValueError('Unsupported recipe arithmetic: '+source)
            if isinstance(node, ast.Name) and node.id != 'p':
                raise ValueError('Unknown recipe symbol: '+node.id)
            if isinstance(node, ast.Attribute) and not (isinstance(node.value, ast.Name) and node.value.id == 'p'):
                raise ValueError('Only numeric parameters may be referenced')
        return float(eval(compile(tree, '<recipe arithmetic>', 'eval'),
                          {'__builtins__': {}}, {'p': self.parameters}))

    def addObject(self, kind, name):
        if name in self.nodes:
            raise ValueError('Duplicate construction feature '+name)
        node = Node(self, kind, name)
        self.nodes[name] = node
        return node

    def getObject(self, name):
        return self.nodes[name]

    def triangle(self, name, rotation, xyz, direction, length, a, b):
        node = self.addObject('TrianglePrism', name)
        node.spec = (rotation, xyz, direction, length, a, b)
        return node


class Node:
    def __init__(self, graph, kind, name):
        self.graph, self.kind, self.Name = graph, kind, name
        self.Placement = App.Placement()
        self.expressions = {}
        self._shape = None

    def setExpression(self, prop, expression):
        self.expressions[prop] = expression

    @property
    def Shape(self):
        if self._shape is None:
            self._shape = self._evaluate()
        return self._shape.copy()

    def _evaluate(self):
        val = lambda key: self.graph.number(self.expressions[key])
        if self.kind == 'Part::Box':
            shape = Part.makeBox(val('Length'), val('Width'), val('Height'))
        elif self.kind == 'Part::Cylinder':
            shape = Part.makeCylinder(val('Radius'), val('Height'))
        elif self.kind == 'Part::Cone':
            shape = Part.makeCone(val('Radius1'), val('Radius2'), val('Height'))
        elif self.kind == 'Part::MultiFuse':
            shape = self.Shapes[0].Shape
            for item in self.Shapes[1:]:
                shape = shape.fuse(item.Shape)
            return shape.removeSplitter()
        elif self.kind in ('Part::Cut', 'Part::Common'):
            method = 'cut' if self.kind == 'Part::Cut' else 'common'
            return getattr(self.Base.Shape, method)(self.Tool.Shape).removeSplitter()
        elif self.kind == 'TrianglePrism':
            rotation, xyz, direction, length, a, b = self.spec
            base = App.Vector(*(self.graph.number(e) for e in xyz))
            points = [App.Vector(), App.Vector(self.graph.number(a), 0, 0),
                      App.Vector(0, self.graph.number(b), 0)]
            points = [rotation.multVec(point)+base for point in points]
            # Exact axis-aligned bevel planes avoid coplanar Boolean slivers
            # caused by sin(90/180/270 degrees) roundoff in either kernel.
            points = [App.Vector(*(round(c,10) for c in (p.x,p.y,p.z))) for p in points]
            face = Part.Face(Part.makePolygon(points+[points[0]]))
            return face.extrude(direction*self.graph.number(length))
        else:
            raise ValueError('Unsupported construction feature '+self.kind)
        base = App.Vector(*(val('Placement.Base.'+axis) for axis in 'xyz'))
        shape.Placement = App.Placement(base, self.Placement.Rotation)
        return shape
