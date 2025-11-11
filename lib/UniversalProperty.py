class ClassProperty:
    """Class property with getter, setter, deleter, accessible via class or instance."""

    def __init__(self, fget):
        self.fget = fget
        self.fset = None
        self.fdel = None
        self.__doc__ = fget.__doc__

    def __get__(self, instance, owner):
        return self.fget(owner)

    def __set__(self, instance, value):
        if self.fset is None:
            raise AttributeError("can't set attribute")
        cls = type(instance) if instance is not None else owner
        self.fset(cls, value)

    def __delete__(self, instance):
        if self.fdel is None:
            raise AttributeError("can't delete attribute")
        cls = type(instance) if instance is not None else owner
        self.fdel(cls)

    def setter(self, fset):
        self.fset = fset
        return self

    def deleter(self, fdel):
        self.fdel = fdel
        return self


class StaticProperty:
    """Static property with getter, setter, deleter, accessible via class or instance."""

    def __init__(self, fget):
        self.fget = fget
        self.fset = None
        self.fdel = None
        self.__doc__ = fget.__doc__

    def __get__(self, instance, owner=None):
        return self.fget()

    def __set__(self, instance, value):
        if self.fset is None:
            raise AttributeError("can't set attribute")
        self.fset(value)

    def __delete__(self, instance):
        if self.fdel is None:
            raise AttributeError("can't delete attribute")
        self.fdel()

    def setter(self, fset):
        self.fset = fset
        return self

    def deleter(self, fdel):
        self.fdel = fdel
        return self


classproperty = ClassProperty
staticproperty = StaticProperty
