class Scope(object):
    """
    Part of a file that a permission applies to. The constants are in ascending order:
    a permission on a scope also applies to each lower scope.

    .. attribute:: SUMMARY

        Limited information about the study, for example the title and the owner.
        Only :attr:`FilePermission.VIEW` applies.

    .. attribute:: METADATA

        The metadata of the study itself (the Study tab), without the entities of the study.

    .. attribute:: CONTENT

        The study and all its entities (for example sample groups, signal data and attachments),
        with their metadata and data.
    """
    SUMMARY = "SUMMARY"
    METADATA = "METADATA"
    CONTENT = "CONTENT"


class FilePermission(object):
    """
    Action on a part of a file. :class:`Scope` gives the part.

    .. attribute:: VIEW

        Find and read the file.

    .. attribute:: EDIT

        Change the file. This action includes :attr:`VIEW`.

    .. attribute:: EXPORT

        Use the export functions. File filters cannot use this action.
    """
    VIEW = "VIEW"
    EDIT = "EDIT"
    EXPORT = "EXPORT"
