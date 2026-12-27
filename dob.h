// SPDX-License-Identifier: MIT
#ifndef NID_DOB_H
#define NID_DOB_H
#include <string.h>

static int validate_date(const char *date) {
    static const int days[] = {0,31,28,31,30,31,30,31,31,30,31,30,31};
    if (!date || strlen(date) != 10) return 0;
    for (int i = 0; i < 10; ++i) {
        if (i == 2 || i == 5) {
            if (date[i] != '-') return 0;
        } else if (date[i] < '0' || date[i] > '9') return 0;
    }
    int day = 10 * (date[0] - '0') + (date[1] - '0');
    int month = 10 * (date[3] - '0') + (date[4] - '0');
    int year = 0;
    for (int i = 6; i < 10; ++i) year = year * 10 + (date[i] - '0');
    if (year < 1900 || year > 2007 || month < 1 || month > 12) return 0;
    int leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    return day >= 1 && day <= days[month] + (month == 2 && leap);
}
#endif
