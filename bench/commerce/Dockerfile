FROM php:8.4-apache
COPY --from=mlocati/php-extension-installer /usr/bin/install-php-extensions /usr/local/bin/
RUN install-php-extensions bcmath gd intl pdo_mysql soap sockets xsl zip ftp @composer
RUN a2enmod rewrite headers && printf 'memory_limit=2G\nzend.assertions=-1\n' > /usr/local/etc/php/conf.d/bench.ini \
 && sed -ri 's!/var/www/html!/var/www/html/pub!; s!AllowOverride None!AllowOverride All!' /etc/apache2/sites-available/000-default.conf /etc/apache2/apache2.conf
USER www-data
ENV COMPOSER_HOME=/tmp/composer
RUN composer create-project --no-dev --no-interaction --repository-url=https://repo.mage-os.org/ mage-os/project-community-edition /var/www/html 4.2.0 && rm -rf /tmp/composer
USER root
RUN install -d -o www-data -m 700 /var/local/commerce-mail
COPY --chmod=755 sendmail /usr/sbin/sendmail
