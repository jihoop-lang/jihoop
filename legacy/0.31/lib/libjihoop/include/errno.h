#ifndef _JIHOOP_ERRNO_H
#define _JIHOOP_ERRNO_H
int *__errno_location(void);
#define errno (*__errno_location())
#define ENOENT 2
#define EIO 5
#define ENOMEM 12
#define EACCES 13
#define EEXIST 17
#define EINVAL 22
#define ERANGE 34
#define ENAMETOOLONG 36
#define EOVERFLOW 75
#endif
