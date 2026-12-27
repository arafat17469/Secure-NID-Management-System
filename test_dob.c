// SPDX-License-Identifier: MIT
#include <assert.h>
#include "dob.h"

int main(void) {
    assert(validate_date("29-02-2000"));
    assert(validate_date("01-01-1900"));
    assert(validate_date("31-12-2007"));
    assert(!validate_date("29-02-1900"));
    assert(!validate_date("31-04-2004"));
    assert(!validate_date("01-01-2008"));
    assert(!validate_date("00-01-2000"));
    assert(!validate_date("10-13-2000"));
    assert(!validate_date("1-01-2000"));
    assert(!validate_date("10-01-2000x"));
    assert(!validate_date("10/01/2000"));
    assert(!validate_date(NULL));
}
